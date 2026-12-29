# Sessions beside the main line

Read when your session is a side card, a tweak, an owner request or the effects side project. Moved word for word from PLAN.md on 2026-12-17; PLAN.md's "How a session works" says what changed then (each card is a file, `tools/session.py` writes the records).

## Side by side (owner, 2026-11-22; written at Gate 12c)

Some cards may run in sessions at the same time, so Mir's scale goes
faster:

- **Which cards.** At Gate 17: T181 then T182, T183, T185, and T186 once
  T181 is merged, may run beside the main line (T172 to T180). T184 waits
  for the two figure packs the owner attaches to a release. T181, T182 and
  T183 all touch `main.gd`, and T185 shares `tools/tests/fx.gd` with T182:
  their pull requests merge one at a time ("One merge at a time"). T184
  renders with `render_chars.py` and T185 with `render_fx.py`, which write
  no `data/props.gd`, so they may render while a main-line card does.
  Since 2026-12-26 (owner): T195 and T196 may run at the same time, and T197
  once T195 is merged (both rewrite `data/sprites.gd`): `plan/cards/group_feel.md`.
  Since 2026-12-28 (owner; Gate 18 skipped): three lines, one session each: **the land** (T187, T206, then T188 to T191 in turn, and T205), **the party**
  (T201's rest, T204, T202, T203 in turn) and **T193**, which changes no game file. `session.py start` does not know these three, so look here:
  - T205 never beside T187, T206, T189, T190 or T191: they rewrite the same generated files (`data/props.gd`, one line; `data/world_saltmere.gd`; `tiles/baked/`);
    not beside T188 either (`world.gd`, `data/maps.gd`, the bakes). It takes a turn between two of them.
  - T207 (the drowned in the chapel's pews) comes after T205 and keeps the same rule: never beside T188 to T191.
  - T191 never beside T203: both rewrite `data/dungeons.gd`.
  - T198 waits for the owner's word on its renders (`GEAR.md`), and goes after T193: a class that moves its own way needs every weapon three times.
  A gate may mark cards that can
  run side by side; no card
  after a `GATE` starts before that gate's review.
- **Main line and side.** The first unticked card is the main line; any
  other card allowed above is a side card. A side session works like any
  other (pull request, final message) but keeps its record out of this
  file ("Side records") and leaves "Next
  session" alone: only a main-line session rewrites it, giving the next
  main-line message and, under it, one message for each side card that
  may start. A side session's final message ends with the next side
  card's message instead (if one is left).
- **Never twice.** Before a side card starts, check with step 2's lists
  that no open pull request, unmerged branch's Log line or side record
  already does it.
- **One merge at a time.** The owner merges one green pull request at a
  time. If that leaves another open pull request with a conflict (two Log
  rows on one line, as a rule), the owner tells its session: "Main moved:
  merge origin/main into your branch, keep both sides, then push." The
  session checks out its branch from origin if its copy is gone, runs
  `git fetch origin main && git merge origin/main` (never a rebase or a
  force push), keeps both sides' lines, pushes, and reports the new CI
  check; the owner merges it once that is green.

## Side records (owner, 2026-12-04)

Two sessions writing this file at once caused nearly every merge conflict:
of 192 merges (2026-11-12 to 12-04), 21 conflicted, 19 of them over Log rows
and ticks in this file (one in `main.gd`, one in `build.yml`). The effects
side project keeps its record in a file of its own and never had one. So:

- **Only the main line writes this file's Log**: the session doing the first
  unticked card, and a gate review. Every other session (a side card, a
  tweak, an owner request) writes its record in a new file of its own,
  `side/<date>-<card or topic>.md`, and never edits this file's Log, ticks,
  Parking lot or "Next session", nor `tools/budget.json` (the main line's
  next record covers its CI run).
- **A record holds** its Log row in the Log's columns, `Tick: <id>` if it
  finished a card, and any Parking lot lines under `Parking lot:`. Nothing
  else: it is folded in and deleted. CI skips `.md` pushes, so a record
  alone builds nothing.
- **Planning requests** (new cards, a rule) still edit this file's cards and
  rules, as they must, but their Log row is a side record too: the top of
  the Log is where two sessions collide.
- **Folding in.** A main-line session, first thing at its end-of-session
  steps, moves every record in `side/` on `origin/main` into this file (Log
  rows in date order, ticks, Parking lot lines) and deletes those files in
  the same commit. Records on branches not yet merged wait for the next one.
  A side session only adds its own file, so folding never conflicts.
- CLAUDE.md, code and data are edited as before; if one conflicts, "One
  merge at a time" applies. The effects side project keeps EFFECTS.md as
  its record.

## Tweaks (numbers the owner sets by eye)

A light's strength or position, a colour, a price: these are not cards.
Once T35 is in, the owner sets lights and fires in the dev menu on the
phone, taps **Copy**, and pastes the lines into a session:

> Read PLAN.md and apply these tweaks: <pasted lines>. Then open a pull request and stop.

A tweak session edits only the data lines it is given (`data/maps.gd`,
`data/items.gd`, …), runs the playthrough once, takes no images, has a
budget of **10** tool calls, and writes a side record ("Side records"). Several tweaks go in
one session. It does not tick or rewrite queue items, and leaves "Next
session" as it is.

## Owner requests

A request that is neither a card nor a tweak either plans or builds.
Planning ends in cards (the draw-call margin took ~12 calls). Building has
a card's budget, 40 tool calls, and the stop rules; past it, commit what
works and write the rest as a card (Gate 11 counted the pianist at ~105
calls with no card, the tavern at ~45). Either way its Log row is a side
record ("Side records").

**Voice notes** (owner, 2026-12-28). The owner can speak a note in the browser game (the Note button beside Dev) and give a session the
`mir-notes-*.zip` that Dev -> Notes saves. Whatever the session is (a tweak, a request, a gate review), it runs
`python3 tools/voice_notes.py <zip>` first, looks at each note's picture, and takes the words as the owner's play notes
(`.claude/rules/voice_notes.md`). Several notes are sorted like a gate's: small ones done within the budget, the rest cards.

## Side project: effects (owner, 2026-12-02)

Strike and spell effects are designed beside the main line, in files of their
own, so the two never conflict:

- **Its files.** An effects session is an owner request that touches only
  `EFFECTS.md`, `tools/fx/` and `tools/mockups/effects_*.png`. It never edits
  this file, CLAUDE.md, game code or data. Main-line sessions never edit those
  three. Its record is EFFECTS.md's comparison log, not this file's Log.
- **No CI.** CI already skips a push that changes only docs and `tools/`
  (`build.yml`'s `paths`), so an effects branch never builds or publishes over
  the main line. Its pull requests have no check; merge them any time, in any
  order with the main line's. Keep that rule in `build.yml`.
- **Not main-line work.** Step 2's check passes over effects branches and pull
  requests, and "Next session" never names one.
- **Into the game.** An effect reaches the game only as a card in the queue,
  written at a gate from EFFECTS.md (Later: "Spell effects").
- **To start one:** "Read PLAN.md and EFFECTS.md, then <what to change>.
  Effects side project: its files only." `tools/fx/README.md` says how the
  mock-ups are redrawn.
