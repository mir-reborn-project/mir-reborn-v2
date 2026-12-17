| 2026-12-17 | Owner request (planning): the plan split into files | DONE | ~180 | None (only .md files and tools/) | CLAUDE.md cut from 855 lines to 157 with each system's notes moved word for word into path-scoped .claude/rules/*.md, PLAN.md split into plan/cards/<id>.md, plan/{art,places,sessions,gates,later,log}.md and a 270-line core, and tools/session.py doing start, finish, queue, new-id, fold, check and archive; T148 (PR #244) merged with no Log row or side record, so its card's Status says done. |

Parking lot:
- Gate 16b: judge the split after a few sessions (tool calls per card against T111+'s 1.57x budget, merge conflicts on PLAN.md) and add any branch left unmerged on purpose to STALE in tools/session.py.
