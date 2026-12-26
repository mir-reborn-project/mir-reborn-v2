# The feel of a fight (owner, 2026-12-26)

What T195, T196 and T197 share. The fights were worked on in one long session, 2026-12-25 to 26 (pull request 328: the blow, the swing, the flinches,
the bites, three true wind-ups); the owner asked for the rest as cards, run together where they can be ("Should these be cards and sessions run together?").

- **Two at a time, and only one that draws animation.** T195 and T197 both rewrite `data/sprites.gd`, one line of 92,000 characters that no merge can
  join, so T197 waits for T195 to be merged. T196 draws nothing and never touches `sprites/` or `data/sprites.gd`: it runs beside either.
  T199 (what T195 left) and T198 (the weapons; both the owner, 2026-12-26) rewrite it too. In turn: T197, T199, T198, so that the weapons' recoil is drawn once, in its last shape.
- **`main.gd` is shared.** T195 keeps to `damage_hero`, `update_hero` and `monster_bite`; T196 to `update_prop_fade`, the minimap's node, `start_tell` and what sets sizes.
  Pull requests merge one at a time ("Side by side", `plan/sessions.md`); the second merges `origin/main` in first and its CI runs again.
- **One test build.** Each green push replaces the last on itch.io and the `dev` release. End your final message with which session's build is up now. Once
  both are merged, `main` builds again and holds both.
- **Rules of a fight** (`feel.md`; all hold): no screen shake (Gate 2); the warning before a blow, its damage and the time between blows stay as they are
  (`tools/balance.py`); feet stay planted; a held pose reads as a statue; what is not seen in play at 88 px is not there.
- **How it is judged.** Film before and after with the same fights (`tools/tests/fight_film.gd`). `fight_check.py` and `motion_check.py` measure; the Swordmaster sees
  new against old without being told which is which (`tools/exam/` says why); the Dancing Master sees a new clip by itself. One send-back each, then the owner. A mark is
  reported as given, a REVISE too.
- **Drafts:** three at most, looked at yourself on a sheet before any reviewer is called. (The swing took five drafts and 318 steps, the first flinch six and ~400.)
- The owner reads on a phone: a before-and-after picture, both links, and what to try, in plain words.
