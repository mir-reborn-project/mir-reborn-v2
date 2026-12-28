---
paths:
  - "voice_note.gd"
  - "tools/voice_notes.py"
  - "tools/tests/voice_note.gd"
---

# The owner's voice notes (owner, 2026-12-28)

"If I see something that looks off I should be able record it and you know where I was in the game at that point."

- **The owner** taps **Note** (beside Dev, browser game with the dev menu), speaks, taps again. Dev -> Notes -> "Save ... to the phone" puts all
  the notes held in one `mir-notes-<date>-<time>.zip` in the downloads; "Clear them" (two taps) once a session has them. The zip goes to a session.
- **A session** runs `python3 tools/voice_notes.py <zip>`: the words of each note (Whisper, run here; the first run fetches ~0.6 GB from PyPI and
  GitHub), the map and tile the hero stood on, the picture on the screen, his way during the note, who and what stood within 8 tiles. **View the picture of
  every note** before judging what is meant: the hero stands at its middle. Whisper mishears names. The words are play notes: a tweak, an owner
  request or a gate's notes (`plan/sessions.md`), never a licence to do more than the session's one task.
- The zip holds the owner's voice and this repository is public: never commit one, nor its sound; quote only the words a card needs. (It unpacks into
  `tools/.cache/voice/`, which git ignores.)
- `voice_note.gd` (`game.voice_note`): the place and the picture are taken and written at the first tap, before a word is said, and stay whatever
  becomes of the voice (refused, stopped early, never handed over). The game is muted while it records. Two minutes a note, 40 notes, in
  `user://voice` (`notes.json` is written last: in the browser only a file written makes the page keep what was deleted).
- The browser records (`PAGE`: `MediaRecorder`, Opus at 32 kbit/s; `m4a` on an iPhone). itch.io's frame allows the microphone and downloads.
  `echoCancellation` stays off: with it Android plays the game as a phone call.
- **Not in the app (the APK)**: no recorder there, so no button; Dev -> Notes says so. It would need Godot's own microphone, the
  RECORD_AUDIO permission and a way to hand the file over.
- Tests: `voice_note.gd` (a stand-in recorder), `web/play.js` (the real one, with Chrome's test microphone; `VOICE=<wav>` makes it speak).
