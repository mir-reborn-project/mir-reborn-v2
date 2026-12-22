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
  Drifting Salt only. The boat has it too, if you tap the ground while the screen fades. So has Shoulder Rush
  (`main.gd:2368-2385`, found in wave 2) when pressed just as a step begins, about 1 press in 11 on the run: he is drawn up to
  5 tiles from where he is until his next step.
- **Test:** `supply.gd` reads salts standing still.
- **Fix:** small (stop the step when a map loads, when the boat lands and when he rushes).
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

## Wave 2: the hero's fighting; monsters, bosses, crew and townsfolk

**Wave 2 finished.** 12 confirmed (13 claims; Shoulder Rush has 1.9's cause and is written there), 0 unsure, 0 refuted.

### 2.1 Cinder Step and Rekindle carry you out, then the hero runs straight back to the foe. Severity 2

- **Where:** `main.gd:2389-2397` (`step_to`), called at `main.gd:2179` and `2325`; `main.gd:1945-1961`.
- **Steps:** as an Ashcaller, tap a foe, fight it, press Cinder Step. Or let a blow kill you with Rekindle learned.
- **Cause:** the step out does not make him let go of the foe you tapped, so on the next frame he walks back to it, in under a
  second. With Rekindle he does so at 1 health. A swing just begun also lands from up to 4 tiles away. SKILLS.md: "Vanish in ash
  and step out". The Captain's pool had the same fault and was fixed (T152); these two were not.
- **Test:** `classes.gd` looks at where he lands, not at what he does next.
- **Fix:** small (let go of the foe, as the pool does).
- **On your phone:** "Build: Battle-mage" at 15, spawn a Barrow Bones, tap it, let him strike once, press Cinder Step.

### 2.2 Old Ember heals to full if you fight her against her den's east wall. Severity 2, narrow

- **Where:** `data/maps.gd:279-311` (the den has no `"leash"`), `main.gd:70`, `main.gd:3095-3101`, `main.gd:2878-2891`.
- **Steps:** in her den, stand in the last column on the right (x = 32, y 2 to 9) and let her come to you.
- **Cause:** beside you she is 11 tiles from home, and without the key a monster gives up past 10. She heals to full, her cubs vanish
  and she walks home. T70 says dungeon maps have 18, and all seven floors do; her den was left out. You did approve the walk home
  itself ("Fair, keep it"); this is only the missing 18 in a closed boss room.
- **Test:** none; the test chamber has the 18.
- **Fix:** small (one key).
- **On your phone:** Go → "Warrens boss", God mode, stand at x = 32 (under the minimap) and hit her as she comes.

### 2.3 Cinder Step's ranks do nothing, and marking it wastes your five power stacks. Severity 2

- **Where:** `abilities.gd:296`, `main.gd:2124-2141`, `main.gd:2175-2183`.
- **Steps:** (a) use Cinder Step until it reaches rank 2 or 3. (b) Have Wenna mark it for Cinders, get five kills, cast it.
- **Cause:** the reach is always 4 tiles; SKILLS.md says 4, 5 and 6 by rank. The banner still announces the rank. A marked cast
  spends the five stacks and does what a plain one does (only a Hagstone in its ring is doubled).
- **Test:** none.
- **Fix:** small for the ranks; what the power move should do is your choice.
- **On your phone:** "Build: Pyre" at 15 (rank 3): in open ground beside a foe he never lands more than 4 tiles away.

### 2.4 The sailors do not leap when you cast at a foe you have not tapped. Severity 2

- **Where:** `main.gd:2120`, `crew.gd:363-364`.
- **Steps:** as a Saltbinder with sailors up, stand 5 or 6 tiles from a foe, do not tap it, press Salt Charm or Bitter Mark.
- **Cause:** the crew are handed the spell's hit in place of the monster and see nothing alive. If you did tap a foe that is out of
  the spell's reach, they leap at that one while the spell strikes another. The panel's text: "a foe you strike or cast at".
- **Test:** `classes.gd` tests the leap with a tapped foe only.
- **Fix:** small.
- **On your phone:** "Build: Drowned Lord", raise the Captain, wait for sailors, cast at an untapped foe, then tap it and cast again.

### 2.5 Lingering Salt does not lengthen Bitter Mark's salt. Severity 2, mild

- **Where:** `main.gd:2187`, `main.gd:2936-2950`; the passive is used only at `main.gd:2992`.
- **Steps:** as a Saltbinder with both, mark a tough foe and count the pale blue numbers.
- **Cause:** the salt runs 8 seconds with or without the passive. SKILLS.md names "the mark's salt" among what lasts a quarter
  longer, and `tools/balance.py` counts it.
- **Test:** `skills.gd` checks Marsh Rot only.
- **Fix:** small (the salt needs its own clock; the mark's +20% stays 8 s).
- **On your phone:** "Build: Tidewarden" at 15, spawn Old Ember, mark her, time the numbers.

### 2.6 Brine Blood does not raise leech, though its text says it does. Severity 2, tiny in play

- **Where:** `stones.gd:153-163`; the bonus is used only at `main.gd:1869`, `2087` and `2167`.
- **Steps:** as a Saltbinder with Brine Blood, wear a Bloodstone or carry Den Mother's Fang and hit things.
- **Cause:** leech was written after the passive and never got its +20%. Text: "+20% healing received (Brine Mend, potions, leech)."
- **Test:** `skills.gd` checks a potion only.
- **Fix:** small.
- **On your phone:** about 1 health in 5, too small to see; compare the Training panel's text.

### 2.7 Creeping Blight poisons monsters that are immune to poison. Severity 2, mild, in your favour

- **Where:** `main.gd:3024-3035`; the immunity is applied only at `main.gd:2986-2992`.
- **Steps:** as a Saltbinder with Creeping Blight and a Toadstone in Salt Charm, kill a poisoned fox beside a Restless Bones.
- **Cause:** the poison is handed on without asking whether the next foe can be poisoned. A foe can also get past the limit of 5
  doses this way. SKILLS.md: the dead are "immune".
- **Test:** `classes.gd` creeps rot between foxes only.
- **Fix:** small.
- **On your phone:** "Build: Blight" at 15, spawn a Restless Bones and a Bramble Fox side by side, charm the fox to death.

### 2.8 Vael fights under Old Ember's name and calls Old Ember's cubs. Severity 3

- **Where:** `main.gd:3148`, `3151-3152`, `3183`, `3206`.
- **Steps:** fight the boss of the Hollow Deep.
- **Cause:** the boss banners and the cubs were written for Old Ember and never ask which boss it is. You read "Old Ember rears up",
  "Old Ember calls her cubs!" (three orange Ember Cubs in the crypt) and "Old Ember is enraged!", then "Vael has fallen!".
- **Test:** `dungeon2.gd` checks only that she stands there.
- **Fix:** small for the names; which young she calls (Hollow Pups exist) is your choice.
- **On your phone:** Go → "Hollow Deep boss", God mode, stand near her for 5 seconds.

### 2.9 Warden Hale, Tolvar and the trainers vanish for a second when you talk to them. Severity 3

- **Where:** `main.gd:1371-1374`, `main.gd:582-587`.
- **Steps:** tap Warden Hale from his left. Or tap a trainer of another class.
- **Cause:** they are told to play the merchant's beckoning gesture, which only the merchant has; a figure without the clip is
  hidden for its 0.9 s. The name stays in the air. Your own trainer's window covers it.
- **Test:** none.
- **Fix:** small (greet only with a clip to greet with).
- **On your phone:** Go → "Warden Hale", and tap him.

### 2.10 Most of a fox pack south-west of town stands inside the sea cliff. Severity 3

- **Where:** `world.gd:617-633` against `world.gd:652`; `data/spawns.gd:36`.
- **Steps:** walk out of the west gate to the shore at about 70:238.
- **Cause:** the pack's places are chosen before the cliff is laid, so 53 of its 74 possible tiles are under rock (T163's cliffs are
  newer than the list). You see health bars and red dots in the cliff that never come for you; spells hit them. One killed there
  does not return until the map loads again. The packs at the two dungeon mouths may lose one each.
- **Test:** `spawns.gd` uses a made-up list elsewhere.
- **Fix:** small (choose the places after the rocks are laid).
- **On your phone:** Go → "→ cottage_west", walk west out of the gate, then south-west.

### 2.11 The Captain stays behind, his time stopped, when you are more than 20 tiles away. Severity 3

- **Where:** `main.gd:1306-1307`; `boat.gd:115-121`; `main.gd:2683-2693`.
- **Steps:** as a Saltbinder with the Captain up, row to the island, or read a Drifting Salt, or outrun him for about 17 s.
- **Cause:** everyone more than 20 tiles away is put to sleep, the crew too: they do not follow and their 40 s do not run. His text
  says he "follows you".
- **Ways out:** press his ring and he comes at once.
- **Test:** none.
- **Fix:** small.
- **On your phone:** "Build: Drowned Lord", raise him on the quay, row to the island.

### 2.12 Long Binding's endless Captain stays after a talent Reset. Severity 3, in your favour

- **Where:** `crew.gd:91`, `talents.gd:75-77`, `main.gd:816-817`.
- **Steps:** with Long Binding, raise the Captain, reset the talents, spend the points on the other half of the fork.
- **Cause:** his time is set when he rises and nothing changes it after. You then have both halves until he falls.
- **Test:** none.
- **Fix:** small (on a Reset, give him the 40 s he would have had).
- **On your phone:** "Build: Drowned Lord", Gold +100, raise him, Talents → Reset, wait a minute.
