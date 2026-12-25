---
paths:
  - "tools/exam/**"
  - ".claude/agents/**"
---

# The reviewers' exam (owner request, 2026-12-25)
- `tools/exam/README.md` says how to run it, `tools/exam/RESULTS.md` what each reviewer scored.
- A picture with `"kept": true` in `tools/exam/*.json` is held back to test with: never quote it or its words in an agent's
  brief, `STYLE.md` or a card. After changing a brief, run the exam again on pictures it was not
  tuned on, the old brief beside the new, and add the scores to `RESULTS.md`.
- The owner's yes after send-backs means "good enough to move on", never "good" (their words are in the README): the bar is above it.
