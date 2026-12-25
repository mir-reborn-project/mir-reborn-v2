# The reviewers' exam

Owner request, 2026-12-25: fewer things referred to the owner. A reviewer decides alone only once it is shown to catch what the owner
catches, and more. This measures that; it changes no rule by itself.

**The bar is above the owner's yes** (owner, 2026-12-25: "Sometimes I accept the standard after multiple revisions just to keep things
moving. We need benchmark thats higher than mine"). So:
- A yes after send-backs (`"sure": "after n send-backs"`) means "good enough to move on". It is never proof a picture is good, and a
  reviewer who sends one back is not marked wrong for it.
- What is certain: the owner's send-backs, faults planted in a scratch copy of the game (`"planted"`), and the same place without them
  (`"clean twin"`). These make the pass mark.
- Every picture also gets 0 to 10 against the best pre-rendered games and photographs of the real thing, not against past drafts.

## Files
- `art-lead.json`, `joiner.json`: a picture a line: where it is cut from (`src`, `box`), what it is `meant` to be, the `truth`, how `sure`
  that is, the `fault`, the owner's `words`, `quoted` (its reviewer's brief quotes it, so it proves nothing new), `taste`, `was` (what the
  reviewer said of it at the time), `group` (one piece's drafts are never in one sitting's batch together).
- `kept`: held back. **Never quote a kept picture or its words in an agent's brief, `STYLE.md` or a card**; a brief tuned on the others
  is then tested on these.
- `pics/`: the planted places and their clean twins (Saltmere and the Hollow at 1920x1080).
- `exam.py`: `deal`, then `mark`.

## A sitting
1. `python3 tools/exam/exam.py deal art-lead <scratch>/a1 --batches 7 --seed 1`, then move its `deal.json` away until the marking.
2. One fresh agent a batch, told only to do what `b<n>/prompt.txt` says and to save its lines as `<scratch>/a1/b<n>.txt`.
3. A second sitting with another seed shows whether the reviewer agrees with itself.
4. Put `deal.json` back; `python3 tools/exam/exam.py mark <scratch>/a1 <scratch>/a2 --long`. Read the reasons: REVISE for another
   reason is not a catch. Write `"reason": {"<id>": "R" or "W"}` into `deal.json` by hand and mark again.
5. Copy the sitting into `sittings/<date>/`, the scores into `RESULTS.md`. An approved picture sent back: look at it, and if the
   fault is there, say so in its line (`found`).

New send-backs from the owner go in as they come (a line here), the picture as it was when they saw it.
