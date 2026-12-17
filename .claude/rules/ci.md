---
paths:
  - ".github/**"
---

# CI: what builds, when, and its quotas

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## CI
`.github/workflows/build.yml` builds the web build and runs the tests on every push that changes the game
(not docs, not `tools/` outside `tools/tests/`), and a signed release APK through Gradle only on a manual
"Run workflow" or a commit whose message has `[apk]` (owner, 2026-11-29: the APK isn't played every gate);
every green push puts it on the rolling `dev` pre-release (Releases page, last
push wins), and a numbered *release* is only published on manual "Run
workflow". Workflow artifacts are kept one day and a failed upload never fails
the run: the private repo's free Actions storage (500 MB) filled up after
Gate 8 and blocked every run. On `main` a small first job (`check`) deletes artifacts older than a day and
skips the build when, since one of the last 10 commits that built green, only docs and `tools/` outside
`tools/tests/` changed (37 of November's 40 builds on main): the free 2,000 Actions minutes a month ran
out on 2026-11-29, and the skip saves about a third of them. A job that fails in ~2 s with no runner and no log is that
billing block, not the code. At
Gate 10 (run 163) uploads still hit the quota though no artifact older
than a day is left (storage seems to count over the billing month), so
runs carry no screenshots or test logs until it clears: run Godot
locally to see them. Every green push also publishes a web build to the owner's draft itch.io page (`html5` channel, last push wins); the web build's textures are lossless (T149: but full-colour character sheets lossy WebP) (sharper than the APK's, about four times its texture memory), so judge look in the browser and speed on the APK. Work happens on a feature branch; don't push to main.
