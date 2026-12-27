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

## Public repository and the signing key (owner, 2026-12-19)
The private repository's 2,000 free Actions minutes ran out again on 2026-12-18 (~16 min a build, ~30 builds
on 17–18 Dec), so the owner chose to make it public (done in Settings by the owner): Actions minutes on GitHub's standard runners are free for
public repositories, and the billing block above applies only while it is private. Everything committed, its
history included, is public: never commit a key, token or password. The APK's key was `debug.keystore.b64`
(password `android`, now in the public history, so retired); since 2026-12-19 it is `.github/release.keystore.enc`
(PKCS12, alias `mirreborn`), AES-256 with the `ANDROID_KEY_PASS` secret, which is also the keystore's password.
`build.yml` decrypts it only on APK runs and fails such a run if the secret is missing. APKs signed with the new
key don't install over older ones: uninstall once (that deletes the phone's save).

## Build time on the public runner (2026-12-20)
Public repositories get a 4-core runner: a build took ~10 min (run 596) instead of ~16, the tests ~6.4 of it
(`fx` 135 s, the screenshot tour 64 s, `render_budget` 40 s). Since then the screenshot tour runs only on
"Run workflow" or `[shots]` in the commit message (`SKIP_SHOTS` in `run_all.sh`), and the web copy imports once:
the full-colour sheets keep "Import project"'s `.import` file with mode 2 set to 1, the rest are deleted and
import lossless (byte for byte the old two-pass result, 3,211 files, checked locally; ~35 s sooner). An import
cache (`actions/cache`) was weighed and left out: the imports are ~1.7 min here, the cache would be ~950 MB, and
branches only start warm from a cache saved on `main`, which skips most builds.

## The browser build is played before it is published (owner, 2026-12-27)
"Play the browser build" (`tools/tests/web/run.sh`, `tests.md`) comes between the tests and the two publishing steps, so a
fault there keeps both the itch.io page and the APK as they were. It exports a second web build with the bot in it from
the same project (the published one never holds the bot), and uses the runner's own Chrome with `playwright-core`. It adds
about 4 minutes; the job's cap went from 20 to 30. Its table is on the run's summary page.
