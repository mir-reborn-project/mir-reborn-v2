| 2026-12-28 | Owner request: "a function where I can record a voice note for you while playing the game ... and you know where I was in the game at that point" | DONE | ~30; 4.8M tokens (0.2M new), 24 steps, Opus | see PR #350's check | `voice_note.gd`: a Note button beside Dev in the browser game keeps the owner's voice, the place, the picture on the screen and what stands near; Dev -> Notes saves them as one zip, and `tools/voice_notes.py` turns it into words and places for a session (tried end to end in Chrome, in a frame like itch.io's, on recorded speech); a dev button, so no Lookout |

Parking lot:
- Voice notes in the app (the APK): no recorder there yet, so no Note button; it needs Godot's own microphone, the RECORD_AUDIO permission and a way to hand the zip over.
