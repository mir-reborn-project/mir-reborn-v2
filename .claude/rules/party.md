---
paths:
  - "party.gd"
  - "party_ui.gd"
  - "data/party.gd"
  - "tools/tests/party.gd"
---

# The party from the Tarred Gull (T201, STOPPED 2026-12-27: read "Not finished" first)

Three of Marta's regulars wait inside a dungeon and fight beside the hero. The plan: `plan/cards/group_party.md`.

- `main.party` (`party.gd`): who comes, what they wear, whom they strike, how hard, how they fall. Rows and words: `data/party.gd`. Marta's window:
  `party_ui.gd` (`main.party_with`; she is tapped from 3 tiles, `"reach"` in `NPC_TYPES`, for her guests shut the way to the bar). The word given: `inv.party` {"to", "done"}.
- Each is an NPC of the kind `"mate"` in the crew's list. `npcs.gd` `update_thrall` walks them and `crew_blow` strikes for them; monsters hit them through `crew.aim_for` and `crew.bite`.
  **`Crew.KINDS` is everyone who fights beside him, `Crew.HIS` only the Captain's own** (`is_his`): his clocks, his end and his talents touch `HIS` only.
- `load_map` calls `party.leave()` before and `party.arrive()` after. From outside the dungeon (or Continue on a lower floor) they are all there and whole; from floor to floor those who stand come beside him, hurt as they were.
- Their sheets load a few a frame after the floor stands (`due`, `LOAD_US`), five clips, no `Cast`; `sheets` holds them from floor to floor.
- They go for his foe if it is awake or he stands beside it, else the nearest awake within `FIGHT_RANGE`; more than `BREAK_OFF` tiles from him they leave the fight and run (`n["runs"]`).
- `way()` asks for a path to the target's own tile (the nearest free tile beside it may lie behind a wall). Somebody standing in a one-wide passage makes the way round 80 to 139 steps, or none: then one goes up to them and
  does not set out on the long way. Right behind one of his own he waits, up to 1 s (`WAIT`, `WAITS`): for one who walks before more than a step aside (`ASIDE`), for one who fights before a long one.
- Over 10 tiles off (`SEEN`: at the edge of the screen or past it) they make up the way at `UNSEEN`, 2.4 times his pace.
- Their bars, under his own: `hud.party_rows`; the quest line moves below them.
- Where the card was silent: they mend out of a fight as he does; their gear stops at blue; no names over their heads; the bosses' slams still hit only the hero (T202).

## Not finished
- **Left behind: mended 2026-12-27** (owner, after `main`'s run 754 failed on it). `party.gd` `walked` runs the hero to every stair without a stop, past everything awake: nobody may be over 10 tiles behind for 60 frames (3 s
  of the game; it runs at 3x). Traced: with another of them right before him in a narrow passage, one set out on the long way round after all, away from the hero, for 0.7 s. Before, with six seeds each: `hollow_2` 2 to 61 frames, five
  of them 46 or more, `hollow` 0 to 84. Now, every floor with nine seeds (63 walks): none over, 55 once on `warrens_3`, 36 or less otherwise. That 55 was fair: three foes in turn shut the passage and he cut through each while the hero ran on;
  so it may still go over once in a great while. If it does, look first whether foes held him.
- **Not measured**: memory and draw calls with the three (limit 100 MB; leave out clips over 95), least of all beside the Captain and five sailors. `perf_render.gd` has no party in it.
- **Not seen**: no shot of them in a dungeon was looked at, and the Lookout has not judged them. `screen_fit.gd` takes their bars only when a party is there, and none is there in it yet.
