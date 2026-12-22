# Bug hunt before Gate 17 (owner request, 2026-12-22)

Bugs a player would hit in the game as it was on `origin/main` at `ef02dad`. **Every bug here was found by reading,
not reproduced:** nobody ran the game. Nothing was fixed. Each was claimed by one reader, then traced from the
player's action to the fault by a second reader who tried to disprove it, then looked up in the code a third time.

Severity: **1** loses progress, crashes or traps the player; **2** a wrong result in a fight, gold or a quest; **3** a
visible annoyance. "Small" is a few lines; "a card" needs a session of its own. The Dev menu's places are under Go, its
hero buttons under Hero.

## Wave 1: saves and progress; maps, doors and walking

**Wave 1 finished.** 11 confirmed, 1 unsure, 0 refuted.

### 1.1 Continue always puts you on Saltmere's plaza, never where you left off. Severity 1

- **Where:** `main.gd:801-828`, `world.gd:679-680`, `inventory.gd:334-337`, `main.gd:2696-2706`.
- **Steps:** walk out to the heath or down a dungeon, close the app, open it, tap Continue.
- **Cause:** the start loads the save, then loads Saltmere behind the start screen; that map load saves at once and writes
  the plaza over the saved place. `resume_position` then finds nothing to do. Two more faults wait behind it: on a dungeon's
  first floor it would stand you on the way-out stair itself, which takes you straight out; and the lower floors and the boss
  chambers have no `"mouth"` key, so it would do nothing there. T69's card promises all of these.
- **Test:** `supply.gd` sets the saved place by hand after the load, so it passes.
- **Fix:** a card (the three parts together, with 1.8). It also frees a player caught by 1.2, so fix 1.2 first or with it.
- **On your phone:** Go → "Floor: Deep Runs", close the game, open it, Continue: you are on the plaza.

### 1.2 Drifting Salt can drop you into closed ground with no way out. Severity 1, rare (about 1 use in 140)

- **Where:** `main.gd:2638-2643` (`drift_tile`).
- **Steps:** read a Drifting Salt in Saltmere, with bad luck.
- **Cause:** it takes any free tile 30 or more away and never asks for a path back. One pocket of 359 tiles in the north-east
  (x 234-253, y 14-40) is shut in by the river and rock, and about 42 more tiles lie in 17 tiny pockets. No monsters are there,
  so you cannot even die your way out: only another salt or restarting the game frees you.
- **Test:** `supply.gd` checks the distance only.
- **Fix:** small (take only a tile with a path to the plaza).
- **On your phone:** too rare to wait for. The green land east of the river near 245:28 is the pocket.

### 1.3 A new Ashcaller or Saltbinder starts with the Sellsword's Cleave, and it does nothing. Severity 2

- **Where:** `main.gd:823-825`, `skills.gd:24-27`, `start_screen.gd:233-241`, `main.gd:864-872`.
- **Steps:** New Hero → Start Over (or a first launch), choose Ashcaller or Saltbinder, Begin, tap the skill ring by a foe.
- **Cause:** the rings, health and mana are set up before the class is chosen, when the game takes you for a Sellsword, and
  Begin does not set them up again. Firebolt and Salt Charm have no ring until the first talent, lesson or stone, or a restart.
  Health reads 80 of 55 (or 68) and mana 30 of 90 (or 70).
- **Test:** `start_screen.gd` picks an Ashcaller but does not look at the rings; `hud.gd` rebuilds them itself.
- **Fix:** small (rebuild the rings and fill health and mana on Begin).
- **On your phone:** New Hero → Start Over → Ashcaller → Begin, and look at the ring and the two bars. This erases your hero.

### 1.4 Killing a foe while you stand on a stair or exit takes you through it, and the loot is lost. Severity 2

- **Where:** `main.gd:2020-2024`, `main.gd:1936-1941`, `main.gd:2590-2592`, `world.gd:676`, `main.gd:2748-2760`.
- **Steps:** (a) fight a foe while standing on a `<` or `>` stair tile and kill it. (b) Kill Old Ember while standing on
  20:10 in his den, or Vael on 9:14: the exit opens under you.
- **Cause:** an idle hero on a door tile goes through it, and the kill makes him idle. The new map clears what lies on the
  ground. For Old Ember that is 60-100 gold, 2 potions, a rare item and a cut stone, and he stays dead for 30 minutes. The same
  cause: loot can fall on the exit tile, so tapping it leaves the rest behind; Cinder Step and Shoulder Rush can land on one.
- **Test:** none.
- **Fix:** small (take a door only when he walked to it; never drop loot on one).
- **On your phone:** a level 15 build and God mode, Go → "Warrens boss", stand on 20:10 (under the minimap), let him come.

### 1.5 On the start screen, tapping another class and then Continue changes your saved hero's class. Severity 2

- **Where:** `start_screen.gd:218-241`, `talents.gd:136`, `skills.gd:49-51`.
- **Steps:** with a saved Sellsword, tap the Ashcaller's plaque (even by mistake), then Continue.
- **Cause:** the plaques are not locked for a saved hero and nothing asks. The change is half done: the old rings stay (as
  1.3), the old talents still use up your points until a restart, and the old class's learned passives work for good, so a hero
  can collect them. Changing back restores most of it, but the talent choices are gone once the points have been given back.
- **Test:** `classes.gd` checks the refund on load only.
- **Fix:** small, after your choice: lock the plaques for a saved hero, or allow the change and finish it.
- **On your phone:** as the steps say; tap the old class before Continue the next time to change back.

### 1.6 A dungeon floor forgets the kills far from where you leave it. Severity 2

- **Where:** `main.gd:2819-2828`, `world.gd:981-996`, `world.gd:388`.
- **Steps:** clear the Upper Runs from the entrance to the way down, go down, come straight back up, walk to the entrance.
- **Cause:** monsters more than 3 sectors (48 tiles) away are put aside to save memory, and only the ones still near you are
  remembered when you leave. The far packs are alive again with new elites. T70: "back within 600 s you find them as you left
  them".
- **Test:** `floors.gd` checks a small test floor, where nothing is ever put aside.
- **Fix:** small (remember the put-aside ones too). Best done with 1.7.
- **On your phone:** kill the first pack in the Upper Runs, walk to the way down, go down and up, walk back.

### 1.7 Dungeon monsters never come back while you stay on a floor. Severity 2

- **Where:** `main.gd:3051`; `data/dungeons.gd` (every floor: `"respawns": false` beside `"floor_respawn": 180.0`), written by
  `tools/gen_dungeon.py:2365,2393`.
- **Steps:** clear a room on any dungeon floor and wait there more than 3 minutes.
- **Cause:** T70 to T73 gave the floors a 3-minute return ("Mir's dungeons refill"), but the old key that turns returning off
  was left in and wins. The chests do refill.
- **Test:** none; the test floors lack the old key.
- **Fix:** small, but it changes how hard and how rewarding the dungeons are, so it is your choice.
- **On your phone:** Go → "Floor: Deep Runs", kill a pack, wait 4 minutes beside it.

### 1.8 Daylight Salt is refused on every dungeon floor but the first. Severity 3

- **Where:** `main.gd:2628`; `"mouth"` stands only at `data/dungeons.gd:12` and `:603`.
- **Steps:** buy a Daylight Salt from Odric, go below a dungeon's first floor, read it.
- **Cause:** the lower floors and the boss chambers were never given their dungeon's mouth. The banner says "No dungeon mouth
  to return to"; the salt is kept. Its own text says "From a dungeon, to its mouth."
- **Test:** `supply.gd` reads it on the first floor only.
- **Fix:** small, with 1.1 (the same key).
- **On your phone:** buy one, Go → "Floor: Deep Runs", read it.

### 1.9 A Homeward or Daylight Salt read on the run leaves the view on black ground. Severity 3

- **Where:** `main.gd:2678-2682`, `main.gd:1886-1894`, `world.gd:672-675`; the boat: `boat.gd:115-121`.
- **Steps:** in a dungeon, tap far away, read a Homeward Salt while running and keep running for its 2 seconds.
- **Cause:** the last step's movement is not stopped by the map change, so it draws the hero and the camera on to the old
  dungeon's spot on the new map. It stays so until your next tap, which is read from the wrong place. T158 fixed this for
  Drifting Salt only. The boat has it too, if you tap the ground while the screen fades.
- **Test:** `supply.gd` reads salts standing still.
- **Fix:** small (stop the step when a map loads and when the boat lands).
- **On your phone:** as the steps say, with one Homeward Salt.

### 1.10 The Captain and his sailors can wall you in after a door. Severity 3

- **Where:** `crew.gd:234-252`, `crew.gd:72-84`, `main.gd:1603-1686` (they move only when more than 2 tiles from you).
- **Steps:** as a Saltbinder with the Captain up, walk out of Saltcooper's Cottage; or into the inn with sailors up too.
- **Cause:** they are set on random free tiles beside you, the door's own tile included, they block you, and they never make
  way. Outside the cottage the door tile is the only way off, and by the readers' count the Captain takes it about half the time.
- **Ways out:** press the Captain's ring, read a salt, or wait out his 40 s (with Long Binding he never leaves).
- **Test:** `classes.gd` checks only that they arrive.
- **Fix:** small (keep them off door tiles, or let him change places with them).
- **On your phone:** "Build: Drowned Lord", raise the Captain, go in and out of Saltcooper's Cottage a few times.

### 1.11 Five monsters drawn into two landmark rooms never appear. Severity 3

- **Where:** `data/dungeons.gd`: the Deep Runs' `c` at 127:13, 128:14 and 138:14 (the Foxes' Hearth), the Ossuary's `g` at
  111:102 and 110:104 (the Bone Hall); `world.gd:597` passes over them without a word.
- **Steps:** walk into either room.
- **Cause:** the rooms were drawn with the old kinds' letters, then T138 gave those floors new kinds. The Hearth has its elite and
  one fox instead of a pack.
- **Test:** `floors.gd` does not look for unknown letters.
- **Fix:** small (two letters in `tools/gen_dungeon.py`, then regenerate the floors).
- **On your phone:** Go → "Floor: Deep Runs", walk to about 133:13.

### Unsure

- A damaged `save.json` starts a level 1 hero without a warning, while the old lessons and finished quests stay
  (`inventory.gd:328-346`: written in place, no copy kept). Missing: a way to get there by playing; it needs the phone to kill
  the app in the middle of a write, or a full disk.
