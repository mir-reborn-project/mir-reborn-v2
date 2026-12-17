# tools/fx: the effects mock-ups (a side project)

These scripts draw the effects pictures in `tools/mockups/effects_*.png` that
`EFFECTS.md` refers to: still mock-ups at true phone scale, using the game's own
sprites, floor and fonts plus two free CC0 packs. They are pictures, not game
code. Godot ignores `tools/` (`tools/.gdignore`).

`bash tools/fx/render_all.sh` redraws them all, in about a minute. It needs
python3 with numpy and Pillow, and fetches the packs into `tools/.cache/fx/`
(git-ignored) on first use. To redraw into another folder, pass it:
`bash tools/fx/render_all.sh /tmp/out`. Every sheet is seeded, so it comes out
the same each time.

| Script | Draws |
|---|---|
| `ladder.py` | `effects_ladder.png`: Firebolt, steps 0–5 |
| `cleave2.py` | `effects_ladder_cleave.png`: Cleave, the half moon to the thunder strike |
| `ladders2.py ... charm` | `effects_ladder_salt_charm.png`: Salt Charm, steps 0–5 |
| `flash.py` | `effects_flashfire.png`: Flashfire's call, wave and reach, three strengths |
| `others2.py` | `effects_others.png`: Shoulder Rush and Bind the Drowned (each with its capstone and power move), Flashfire's reach |
| `buffs2.py` | `effects_buffs.png`: Iron Skin, Ash Ward, Brine Mend, each with capstone and power move |
| `keeper.py` | `effects_crypt_keeper.png`: the Crypt Keeper (designed, not built) |
| `compare.py` | `effects_power_colours.png`: each power move before and after its colour |
| `vs_game.py` | `effects_vs_game.png`: every cast of `tools/tests/fx.gd` (run with `FX_EACH=1`) beside the mock-up panel it was built from; needs Godot, so not in `render_all.sh` |
| `gen_fx.py` | the game's effect textures, `fx/fx_*.png` (not run by `render_all.sh`): `python3 -I tools/fx/gen_fx.py . tools/.cache/fx fx`; `fx.gd` plays them |
| `fxlib.py`, `emp.py`, `others.py` | shared drawing code; `emp.py` holds the power colours (EFFECTS.md section 6) |

Superseded designs are kept in the code but never drawn by default:
`ladders2.py ... cleave_first_pass`, `others.py ... buffs_first_pass` and
`others.py ... others_first_pass` write `*_first_pass.png`. Nothing here
overwrites a current sheet with an old one.

## The side project's rules (also in `plan/sessions.md`, "Side project: effects")

- An effects session touches only `EFFECTS.md`, `tools/fx/` and
  `tools/mockups/effects_*.png`. It never edits PLAN.md, CLAUDE.md, game code or
  data, and the main line never edits these files, so the two never conflict.
- Its record is EFFECTS.md's comparison log (section 10), not the plan's Log (`plan/log.md`).
- CI skips a push that changes only docs and `tools/` (`.github/workflows/build.yml`
  `paths`). So an effects branch never builds or publishes a web build or APK
  over the main line's.
- One branch and pull request per round. It has no check, and the owner can merge
  it at any time. Start each round on a **new** branch from `main`. Don't reset
  an old branch to `main`: GitHub would compare its first push with the old
  tip, see the main line's changes, and run CI, which builds and posts a web
  build (2026-12-02, PR #158's first push).
- An effect reaches the game only as a card on the main line, written at a gate.
