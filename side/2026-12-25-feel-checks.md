| 2026-12-25 | The feel checks: movement, fights and the whole screen measured, each with a reviewer that sat an exam (owner request) | DONE | ~60; ≥50.7M tokens (4.0M new), 132 steps, Opus, helpers 18.5M | CI run 715 green | Today's game out of 10: movement 4.6, fights 4.1, the screen 5.6; 23 of 24 planted faults sent back at each sitting; the 7 rule written on T187 only; nothing in the game changed. What to fix first is in .claude/rules/feel.md. |

Parking lot:
- Feel first (owner, 2026-12-25: "Storyline can wait till the feel is there. Feel for me comes from art, animation and combat style."): the order of fixes is proposed at the end of .claude/rules/feel.md (the blow, the screen, the drowned's wrist, then swings, casts and flinches as new renders); no card made until the owner says.
- A 20:9 phone shows black bars on a fifth of its width: project.godot sets no stretch aspect (.claude/rules/feel.md); expanding it needs the HUD's anchors, the fades and the sectors' reach looked at.
