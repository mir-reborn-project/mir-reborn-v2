# Every character at 2x (owner, Gate 16)

What every card of this group shares (moved from PLAN.md's queue on 2026-12-17).

Asked at Gate 16, since T138's sets went from "dull and low resolution" to
passing once rendered at 2x and kept in full colour: "Yes, all of them".
61 sets: 15 in town (barkeep, the six drinkers, farmer, gravedigger,
merchant, pianist, sentry, townsfolk, townsfolk_f, warden), three monsters
(the Drowned, Bones (`skeleton`), the many-tailed fox), five animals
(boar, hare, hind, rook, stag), 24 heroes (`hero_<class>_<g>_<look>`), 8
weapons (`hero_w_<g>_<weapon>`) and 6 start-screen figures. The recoloured
kinds (the trainers, the boatman, the Captain and his sailors) follow
their sets.

Every card here:
- renders at `"super": 2` (T138's `shrink`) and keeps full colour
  (`meta.json` `"full"`, so `pack_sprites.py` doesn't cut it to 256);
- takes the passed set as its target (no target panel; "Art cards");
  its draft is a set beside today's at 1:1 in the game;
- renders here, never on Kaggle (the table), in background commands under
  2 hours; files the ledger;
- may run beside any other card, render cards too: `render_chars.py`
  writes no `data/props.gd` (the reason "Art cards" runs renders one at a
  time).

T150a, T150b and T150c run in parallel (owner, 2026-12-17), one class a
session, each branch from `main`. Their pull requests meet in three files:
- `data/sprites.gd` holds every set's layout on one line (`const SPRITES
  := {...}`; the part after `:=` is JSON), so any two of the three
  conflict there and "keep both sides" can't work line by line. Combine
  it set by set: during the merge, read `git show :1:data/sprites.gd`
  (the base), `:2:` (this branch) and `:3:` (`main`), and take each set
  from the side that changed it (only this card's class from this
  branch, and the other classes from `main`). Write it back in the same
  form on one line, and check that every set in `sprites/` has an entry.
  No re-render or re-pack is needed;
- `tools/render_chars.py` (each class's 2x list and `GROUPS` entry, on
  the same lines) and `tools/style_ledger.json`: keep both sides;
- the web build: T149 left it at 123 MB (run 544), with T149's target of
  132 MB for all three classes. Each card's record gives its own growth
  over the build it merged onto. The card merged last checks all three
  together are within 132 MB; if not, its record says by how much (a
  Parking lot line).
