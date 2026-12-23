# Bug hunt before Gate 17 (owner request, 2026-12-22)

Bugs a player would hit in the game as it was on `origin/main` at `ef02dad`. **Every bug here was found by reading,
not reproduced:** nobody ran the game. Nothing was fixed. Each was claimed by one reader, then traced from the
player's action to the fault by a second reader who tried to disprove it, then looked up in the code a third time.

**In all: 33 confirmed, 4 unsure, 0 refuted, in three waves, all finished.** The checkers threw out no claim whole, though they
corrected many details, so take "confirmed" as "two readers and a third look agree", not as proof: play each one before a fix.

Severity: **1** loses progress, crashes or traps the player; **2** a wrong result in a fight, gold or a quest; **3** a
visible annoyance. "Small" is a few lines; "a card" needs a session of its own. The Dev menu's places are under Go, its
hero buttons under Hero.

**Gate 17 (2026-12-23).** The owner chose on the three that were theirs: 1.5 "Lock the class", 1.7 "Come back after 3 min", 2.3 "Can't be
marked". Those and 2.5 to 2.8 are card T181; 1.10, 2.9, 2.11, 2.12 and 3.6 to 3.10 are T182.

## Wave 1: saves and progress; maps, doors and walking

**Wave 1 finished.** 11 confirmed, 1 unsure, 0 refuted.

### 1.1 Continue always puts you on Saltmere's plaza, never where you left off. Severity 1. Fixed 2026-12-22, T169

- **Where:** `main.gd:801-828`, `world.gd:679-680`, `inventory.gd:334-337`, `main.gd:2696-2706`.
- **Steps:** walk out to the heath or down a dungeon, close the app, open it, tap Continue.
- **Cause:** the start loads the save, then loads Saltmere behind the start screen; that map load saves at once and writes
  the plaza over the saved place. `resume_position` then finds nothing to do. Two more faults wait behind it: on a dungeon's
  first floor it would stand you on the way-out stair itself, which takes you straight out; and the lower floors and the boss
  chambers have no `"mouth"` key, so it would do nothing there. T69's card promises all of these.
- **Test:** `supply.gd` sets the saved place by hand after the load, so it passes.
- **Fix:** a card (the three parts together, with 1.8). It also frees a player caught by 1.2, so fix 1.2 first or with it.
- **On your phone:** Go → "Floor: Deep Runs", close the game, open it, Continue: you are on the plaza.

### 1.2 Drifting Salt can drop you into closed ground with no way out. Severity 1, rare (about 1 use in 140). Fixed 2026-12-22, T169

- **Where:** `main.gd:2638-2643` (`drift_tile`).
- **Steps:** read a Drifting Salt in Saltmere, with bad luck.
- **Cause:** it takes any free tile 30 or more away and never asks for a path back. One pocket of 359 tiles in the north-east
  (x 234-253, y 14-40) is shut in by the river and rock, and about 42 more tiles lie in 17 tiny pockets. No monsters are there,
  so you cannot even die your way out: only another salt or restarting the game frees you.
- **Test:** `supply.gd` checks the distance only.
- **Fix:** small (take only a tile with a path to the plaza).
- **On your phone:** too rare to wait for. The green land east of the river near 245:28 is the pocket.

### 1.3 A new Ashcaller or Saltbinder starts with the Sellsword's Cleave, and it does nothing. Severity 2. Fixed 2026-12-22, T169

- **Where:** `main.gd:823-825`, `skills.gd:24-27`, `start_screen.gd:233-241`, `main.gd:864-872`.
- **Steps:** New Hero → Start Over (or a first launch), choose Ashcaller or Saltbinder, Begin, tap the skill ring by a foe.
- **Cause:** the rings, health and mana are set up before the class is chosen, when the game takes you for a Sellsword, and
  Begin does not set them up again. Firebolt and Salt Charm have no ring until the first talent, lesson or stone, or a restart.
  Health reads 80 of 55 (or 68) and mana 30 of 90 (or 70).
- **Test:** `start_screen.gd` picks an Ashcaller but does not look at the rings; `hud.gd` rebuilds them itself.
- **Fix:** small (rebuild the rings and fill health and mana on Begin).
- **On your phone:** New Hero → Start Over → Ashcaller → Begin, and look at the ring and the two bars. This erases your hero.

### 1.4 Killing a foe while you stand on a stair or exit takes you through it, and the loot is lost. Severity 2. Fixed 2026-12-22, T169

- **Where:** `main.gd:2020-2024`, `main.gd:1936-1941`, `main.gd:2590-2592`, `world.gd:676`, `main.gd:2748-2760`.
- **Steps:** (a) fight a foe while standing on a `<` or `>` stair tile and kill it. (b) Kill Old Ember while standing on
  20:10 in his den, or Vael on 9:14: the exit opens under you.
- **Cause:** an idle hero on a door tile goes through it, and the kill makes him idle. The new map clears what lies on the
  ground. For Old Ember that is 60-100 gold, 2 potions, a rare item and a cut stone, and he stays dead for 30 minutes. The same
  cause: loot can fall on the exit tile, so tapping it leaves the rest behind; Cinder Step and Shoulder Rush can land on one.
- **Test:** none.
- **Fix:** small (take a door only when he walked to it; never drop loot on one).
- **On your phone:** a level 15 build and God mode, Go → "Warrens boss", stand on 20:10 (under the minimap), let him come.

### 1.5 On the start screen, tapping another class and then Continue changes your saved hero's class. Severity 2. Fixed 2026-12-23, T181

- **Where:** `start_screen.gd:218-241`, `talents.gd:136`, `skills.gd:49-51`.
- **Steps:** with a saved Sellsword, tap the Ashcaller's plaque (even by mistake), then Continue.
- **Cause:** the plaques are not locked for a saved hero and nothing asks. The change is half done: the old rings stay (as
  1.3), the old talents still use up your points until a restart, and the old class's learned passives work for good, so a hero
  can collect them. Changing back restores most of it, but the talent choices are gone once the points have been given back.
- **Test:** `classes.gd` checks the refund on load only.
- **Fix:** small, after your choice: lock the plaques for a saved hero, or allow the change and finish it.
- **On your phone:** as the steps say; tap the old class before Continue the next time to change back.

### 1.6 A dungeon floor forgets the kills far from where you leave it. Severity 2. Fixed 2026-12-22, T170

- **Where:** `main.gd:2819-2828`, `world.gd:981-996`, `world.gd:388`.
- **Steps:** clear the Upper Runs from the entrance to the way down, go down, come straight back up, walk to the entrance.
- **Cause:** monsters more than 3 sectors (48 tiles) away are put aside to save memory, and only the ones still near you are
  remembered when you leave. The far packs are alive again with new elites. T70: "back within 600 s you find them as you left
  them".
- **Test:** `floors.gd` checks a small test floor, where nothing is ever put aside.
- **Fix:** small (remember the put-aside ones too). Best done with 1.7.
- **On your phone:** kill the first pack in the Upper Runs, walk to the way down, go down and up, walk back.

### 1.7 Dungeon monsters never come back while you stay on a floor. Severity 2. Fixed 2026-12-23, T181

- **Where:** `main.gd:3051`; `data/dungeons.gd` (every floor: `"respawns": false` beside `"floor_respawn": 180.0`), written by
  `tools/gen_dungeon.py:2365,2393`.
- **Steps:** clear a room on any dungeon floor and wait there more than 3 minutes.
- **Cause:** T70 to T73 gave the floors a 3-minute return ("Mir's dungeons refill"), but the old key that turns returning off
  was left in and wins. The chests do refill.
- **Test:** none; the test floors lack the old key.
- **Fix:** small, but it changes how hard and how rewarding the dungeons are, so it is your choice.
- **On your phone:** Go → "Floor: Deep Runs", kill a pack, wait 4 minutes beside it.

### 1.8 Daylight Salt is refused on every dungeon floor but the first. Severity 3. Fixed 2026-12-22, T169

- **Where:** `main.gd:2628`; `"mouth"` stands only at `data/dungeons.gd:12` and `:603`.
- **Steps:** buy a Daylight Salt from Odric, go below a dungeon's first floor, read it.
- **Cause:** the lower floors and the boss chambers were never given their dungeon's mouth. The banner says "No dungeon mouth
  to return to"; the salt is kept. Its own text says "From a dungeon, to its mouth."
- **Test:** `supply.gd` reads it on the first floor only.
- **Fix:** small, with 1.1 (the same key).
- **On your phone:** buy one, Go → "Floor: Deep Runs", read it.

### 1.9 A Homeward or Daylight Salt read on the run leaves the view on black ground. Severity 3. Fixed 2026-12-22, T169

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

### 1.10 The Captain and his sailors can wall you in after a door. Severity 3. Fixed 2026-12-23, T182

- **Where:** `crew.gd:234-252`, `crew.gd:72-84`, `main.gd:1603-1686` (they move only when more than 2 tiles from you).
- **Steps:** as a Saltbinder with the Captain up, walk out of Saltcooper's Cottage; or into the inn with sailors up too.
- **Cause:** they are set on random free tiles beside you, the door's own tile included, they block you, and they never make
  way. Outside the cottage the door tile is the only way off, and by the readers' count the Captain takes it about half the time.
- **Ways out:** press the Captain's ring, read a salt, or wait out his 40 s (with Long Binding he never leaves).
- **Test:** `classes.gd` checks only that they arrive.
- **Fix:** small (keep them off door tiles, or let him change places with them).
- **On your phone:** "Build: Drowned Lord", raise the Captain, go in and out of Saltcooper's Cottage a few times.

### 1.11 Five monsters drawn into two landmark rooms never appear. Severity 3. Fixed 2026-12-22, T169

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

### 2.1 Cinder Step and Rekindle carry you out, then the hero runs straight back to the foe. Severity 2. Fixed 2026-12-22, T170

- **Where:** `main.gd:2389-2397` (`step_to`), called at `main.gd:2179` and `2325`; `main.gd:1945-1961`.
- **Steps:** as an Ashcaller, tap a foe, fight it, press Cinder Step. Or let a blow kill you with Rekindle learned.
- **Cause:** the step out does not make him let go of the foe you tapped, so on the next frame he walks back to it, in under a
  second. With Rekindle he does so at 1 health. A swing just begun also lands from up to 4 tiles away. SKILLS.md: "Vanish in ash
  and step out". The Captain's pool had the same fault and was fixed (T152); these two were not.
- **Test:** `classes.gd` looks at where he lands, not at what he does next.
- **Fix:** small (let go of the foe, as the pool does).
- **On your phone:** "Build: Battle-mage" at 15, spawn a Barrow Bones, tap it, let him strike once, press Cinder Step.

### 2.2 Old Ember heals to full if you fight her against her den's east wall. Severity 2, narrow. Fixed 2026-12-22, T170

- **Where:** `data/maps.gd:279-311` (the den has no `"leash"`), `main.gd:70`, `main.gd:3095-3101`, `main.gd:2878-2891`.
- **Steps:** in her den, stand in the last column on the right (x = 32, y 2 to 9) and let her come to you.
- **Cause:** beside you she is 11 tiles from home, and without the key a monster gives up past 10. She heals to full, her cubs vanish
  and she walks home. T70 says dungeon maps have 18, and all seven floors do; her den was left out. You did approve the walk home
  itself ("Fair, keep it"); this is only the missing 18 in a closed boss room.
- **Test:** none; the test chamber has the 18.
- **Fix:** small (one key).
- **On your phone:** Go → "Warrens boss", God mode, stand at x = 32 (under the minimap) and hit her as she comes.

### 2.3 Cinder Step's ranks do nothing, and marking it wastes your five power stacks. Severity 2. Fixed 2026-12-23, T181

- **Where:** `abilities.gd:296`, `main.gd:2124-2141`, `main.gd:2175-2183`.
- **Steps:** (a) use Cinder Step until it reaches rank 2 or 3. (b) Have Wenna mark it for Cinders, get five kills, cast it.
- **Cause:** the reach is always 4 tiles; SKILLS.md says 4, 5 and 6 by rank. The banner still announces the rank. A marked cast
  spends the five stacks and does what a plain one does (only a Hagstone in its ring is doubled).
- **Test:** none.
- **Fix:** small for the ranks; what the power move should do is your choice.
- **On your phone:** "Build: Pyre" at 15 (rank 3): in open ground beside a foe he never lands more than 4 tiles away.

### 2.4 The sailors do not leap when you cast at a foe you have not tapped. Severity 2. Fixed 2026-12-22, T170

- **Where:** `main.gd:2120`, `crew.gd:356-358`.
- **Steps:** as a Saltbinder with sailors up, stand 5 or 6 tiles from a foe, do not tap it, press Salt Charm or Bitter Mark.
- **Cause:** the crew are handed the spell's hit in place of the monster and see nothing alive. If you did tap a foe that is out of
  the spell's reach, they leap at that one while the spell strikes another. The panel's text: "a foe you strike or cast at".
- **Test:** `classes.gd` tests the leap with a tapped foe only.
- **Fix:** small.
- **On your phone:** "Build: Drowned Lord", raise the Captain, wait for sailors, cast at an untapped foe, then tap it and cast again.

### 2.5 Lingering Salt does not lengthen Bitter Mark's salt. Severity 2, mild. Fixed 2026-12-23, T181

- **Where:** `main.gd:2187`, `main.gd:2936-2950`; the passive is used only at `main.gd:2992`.
- **Steps:** as a Saltbinder with both, mark a tough foe and count the pale blue numbers.
- **Cause:** the salt runs 8 seconds with or without the passive. SKILLS.md names "the mark's salt" among what lasts a quarter
  longer, and `tools/balance.py` counts it.
- **Test:** `skills.gd` checks Marsh Rot only.
- **Fix:** small (the salt needs its own clock; the mark's +20% stays 8 s).
- **On your phone:** "Build: Tidewarden" at 15, spawn Old Ember, mark her, time the numbers.

### 2.6 Brine Blood does not raise leech, though its text says it does. Severity 2, tiny in play. Fixed 2026-12-23, T181

- **Where:** `stones.gd:153-163`; the bonus is used only at `main.gd:1869`, `2087` and `2167`.
- **Steps:** as a Saltbinder with Brine Blood, wear a Bloodstone or carry Den Mother's Fang and hit things.
- **Cause:** leech was written after the passive and never got its +20%. Text: "+20% healing received (Brine Mend, potions, leech)."
- **Test:** `skills.gd` checks a potion only.
- **Fix:** small.
- **On your phone:** about 1 health in 5, too small to see; compare the Training panel's text.

### 2.7 Creeping Blight poisons monsters that are immune to poison. Severity 2, mild, in your favour. Fixed 2026-12-23, T181

- **Where:** `main.gd:3024-3035`; the immunity is applied only at `main.gd:2986-2992`.
- **Steps:** as a Saltbinder with Creeping Blight and a Toadstone in Salt Charm, kill a poisoned fox beside a Restless Bones.
- **Cause:** the poison is handed on without asking whether the next foe can be poisoned. A foe can also get past the limit of 5
  doses this way. SKILLS.md: the dead are "immune".
- **Test:** `classes.gd` creeps rot between foxes only.
- **Fix:** small.
- **On your phone:** "Build: Blight" at 15, spawn a Restless Bones and a Bramble Fox side by side, charm the fox to death.

### 2.8 Vael fights under Old Ember's name and calls Old Ember's cubs. Severity 3. Fixed 2026-12-23, T181

- **Where:** `main.gd:3148`, `3151-3152`, `3183`, `3206`.
- **Steps:** fight the boss of the Hollow Deep.
- **Cause:** the boss banners and the cubs were written for Old Ember and never ask which boss it is. You read "Old Ember rears up",
  "Old Ember calls her cubs!" (three orange Ember Cubs in the crypt) and "Old Ember is enraged!", then "Vael has fallen!".
- **Test:** `dungeon2.gd` checks only that she stands there.
- **Fix:** small for the names; which young she calls (Hollow Pups exist) is your choice.
- **On your phone:** Go → "Hollow Deep boss", God mode, stand near her for 5 seconds.

### 2.9 Warden Hale, Tolvar and the trainers vanish for a second when you talk to them. Severity 3. Fixed 2026-12-23, T182

- **Where:** `main.gd:1371-1374`, `main.gd:582-587`.
- **Steps:** tap Warden Hale from his left. Or tap a trainer of another class.
- **Cause:** they are told to play the merchant's beckoning gesture, which only the merchant has; a figure without the clip is
  hidden for its 0.9 s. The name stays in the air. Your own trainer's window covers it.
- **Test:** none.
- **Fix:** small (greet only with a clip to greet with).
- **On your phone:** Go → "Warden Hale", and tap him.

### 2.10 Most of a fox pack south-west of town stands inside the sea cliff. Severity 3. Fixed 2026-12-22, T171

- **Where:** `world.gd:617-633` against `world.gd:652`; `data/spawns.gd:36`.
- **Steps:** walk out of the west gate to the shore at about 70:238.
- **Cause:** the pack's places are chosen before the cliff is laid, so 53 of its 74 possible tiles are under rock (T163's cliffs are
  newer than the list). You see health bars and red dots in the cliff that never come for you; spells hit them. One killed there
  does not return until the map loads again. The packs at the two dungeon mouths may lose one each.
- **Test:** `spawns.gd` uses a made-up list elsewhere.
- **Fix:** small (choose the places after the rocks are laid).
- **On your phone:** Go → "→ cottage_west", walk west out of the gate, then south-west.

### 2.11 The Captain stays behind, his time stopped, when you are more than 20 tiles away. Severity 3. Fixed 2026-12-23, T182

- **Where:** `main.gd:1306-1307`; `boat.gd:115-121`; `main.gd:2683-2693`.
- **Steps:** as a Saltbinder with the Captain up, row to the island, or read a Drifting Salt, or outrun him for about 17 s.
- **Cause:** everyone more than 20 tiles away is put to sleep, the crew too: they do not follow and their 40 s do not run. His text
  says he "follows you".
- **Ways out:** press his ring and he comes at once.
- **Test:** none.
- **Fix:** small.
- **On your phone:** "Build: Drowned Lord", raise him on the quay, row to the island.

### 2.12 Long Binding's endless Captain stays after a talent Reset. Severity 3, in your favour. Fixed 2026-12-23, T182

- **Where:** `crew.gd:91`, `talents.gd:75-77`, `main.gd:816-817`.
- **Steps:** with Long Binding, raise the Captain, reset the talents, spend the points on the other half of the fork.
- **Cause:** his time is set when he rises and nothing changes it after. You then have both halves until he falls.
- **Test:** none.
- **Fix:** small (on a Reset, give him the 40 s he would have had).
- **On your phone:** "Build: Drowned Lord", Gold +100, raise him, Talents → Reset, wait a minute.

## Wave 3: shops, loot, quests and training; touch, screen and effects

**Wave 3 finished.** 10 confirmed, 3 unsure, 0 refuted.

### 3.1 Five of the dungeons' monster kinds drop nothing, and their elites always drop a rare. Severity 2. Fixed 2026-12-22, T170

- **Where:** `data/items.gd:95-165` (the loot table has no row for them), `main.gd:2708-2740`, `stones.gd:236-241`.
- **Steps:** go below either dungeon's first floor and kill things.
- **Cause:** T138's new kinds (Gnawer, Cinder Gnawer, Chitter, Crawler, Grubber) never got loot rows. A plain kill gives no gold,
  potion or stone: 73 of the 121 monsters placed in the Deep Runs, 81 of 110 in the Ossuary, and every one of them in the Cinder
  Galleries (145), the Drowned Crypts (79) and the Sunken Nave (103). With no row to measure from, an elite's extra comes out
  at the top grade each time: Den Mother's Fang, the Emberhide Vest or the Cinder Ring, Old Ember's own drops, about 17 in one
  pass of the Galleries. SKILLS.md gives every floor its stones; T19 fixed this same gap for the Hollow Deep's first kinds.
- **Test:** `economy.gd` judges the first floors only.
- **Fix:** small (five loot rows, weighed with `economy.gd`).
- **On your phone:** a level 15 build and God mode, Go → "Floor: Cinder Galleries", kill a pack: nothing falls.

### 3.2 The Mourners' Walk chest throws an item where you cannot reach it. Severity 2. Fixed 2026-12-22, T169

- **Where:** `main.gd:2748-2760` (`drop_spots`), `landmarks.gd:93`; the Barrow Passage's tile 95:139 beside the chest at 96:139.
- **Steps:** in the Barrow Passage, open the chest in the Mourners' Walk, coming from the east as the room leads you.
- **Cause:** loot is laid on any open tile round the chest without asking whether you can get there, and 95:139 is shut in by walls,
  the chest and a set piece. From the usual side it is always the magic item that lands there; from the south-east it is the third
  drop. You see its name and cannot pick it up. By the second reader's sums Cinder Step can, rarely, put an Ashcaller on that tile too,
  with no way to walk out.
- **Test:** `floors.gd` counts the drops only.
- **Fix:** small (close that tile, or lay loot only where a path leads; with 1.4).
- **On your phone:** a level 15 build, God mode, Go → "Hollow Deep start", walk to about 97:138.

### 3.3 With a full bag a quest's item falls at your feet, and the line that says so runs off the screen. Severity 2. Fixed 2026-12-22, T170

- **Where:** `main.gd:1075-1096`, `main.gd:901-904`, `world.gd:676`.
- **Steps:** with all 20 bag slots full, finish a quest that gives an item ("The Old Ember" gives the Ring of Mending), tap Complete Quest.
- **Cause:** the quest is paid and the item is laid on the ground. The banner is one long line that starts at the left edge and runs
  off the right, so its end, "item dropped (bag full)", is never on the screen, and the quest window covers its start. The item's small
  name at your feet is the only sign. It is gone at the next door, and the quest cannot be done again. With room in the bag you only
  miss the line that names the reward.
- **Test:** none.
- **Fix:** small (break the line; keep the quest open until there is room).
- **On your phone:** fill the bag at Odric (Gold +1000), then complete a quest that gives an item.

### 3.4 The stone picker shows only your five dearest kinds of stone. Severity 2. Fixed 2026-12-22, T170

- **Where:** `talent_ui.gd:242-258` (`ids.slice(0, 5)`).
- **Steps:** carry six or more different stones, one a rough Hagstone, and tap Iron Skin's socket in Talents.
- **Cause:** the list is cut at five before anything asks what the socket takes. Iron Skin, Ash Ward, Brine Mend and Cinder Step take
  only a Hagstone, so all five on offer can be refused while the Hagstone in your bag is not shown. There are 18 kinds and grades, and a
  run finds 15 to 25 stones.
- **Way round:** sell, drop or set the others first.
- **Test:** `stones.gd` sets stones without the panel.
- **Fix:** small (show only what fits the socket, or let the list scroll).
- **On your phone:** no Dev button gives stones; loot six kinds, then Talents → an empty socket.

### 3.5 "Quest complete" never shows for the quests to enter a place or kill a boss. Severity 3. Fixed 2026-12-22, T170

- **Where:** `world.gd:442` then `world.gd:692`; `main.gd:2595-2597` then `main.gd:2612`; `main.gd:669-671`.
- **Steps:** accept Tolvar's "Cold Lights" and walk into the Hollow Deep; or kill Old Ember with her quest.
- **Cause:** the banner holds one text, and the map's name or "has fallen!" replaces it before it is drawn. That is 4 of the 6 quests. The
  small quest line does change, but it follows one giver at a time, so with Hale's quest open nothing says Tolvar's is done.
- **Test:** none.
- **Fix:** small (show one banner after the other; with 3.3's).
- **On your phone:** Go → "Tolvar", accept, Go → "Hollow Deep start": only the place's name shows.

### 3.6 Tap a quest giver, then Odric or a trainer: the shop opens and the hero walks off to the quest giver. Severity 3. Fixed 2026-12-23, T182

- **Where:** `main.gd:1817-1838` (`tap_world` lets go of the others, not of the quest giver), `main.gd:2006-2013`.
- **Steps:** tap Tolvar or Warden Hale and, while the hero walks, tap Odric.
- **Cause:** the first tap is never cancelled. When the shop opens the hero turns to the quest giver, and the shop shuts 4 steps later.
  Tapping Odric again on the way does the same; tapping the ground first clears it.
- **Test:** none.
- **Fix:** small (one line).
- **On your phone:** Go → "Saltmere start", tap Tolvar, then Odric.

### 3.7 Marsh Rot's green cloud stays in the world for good. Severity 3. Fixed 2026-12-23, T182

- **Where:** `fx.gd:1592-1609`; `world.gd:387-450` clears the monsters, not the cloud.
- **Steps:** as a Saltbinder with Marsh Rot, charm a foe by a stair and take the stair within 4 seconds. Or die just after a charm.
- **Cause:** the cloud is only taken away while its monster still exists. It then hangs at the same spot on every map until the game
  is closed. The other statuses' effects clear themselves.
- **Test:** `fx.gd` never changes map with it on.
- **Fix:** small.
- **On your phone:** "Build: Blight", Go → "Warrens start", spawn a foe, charm it, at once Go → "Floor: Deep Runs", then back.

### 3.8 Some panels open on top of each other. Severity 3. Fixed 2026-12-23, T182

- **Where:** `main.gd:972-1006` (Talents, Map, Bag), `main.gd:1988-1998` (the boat), `main.gd:1027-1072` and `1104-1113` (shop, trainer, quest).
- **Steps:** (a) tap the boatman, and at his offer tap BAG: the offer lies over the bag's worn items until "Not now". (b) Tap SALTS, tap a
  salt once, tap BAG: the salt's description floats over the bag. (c) Tap Odric from afar, then MAP while walking: the shop opens on
  top of the map.
- **Cause:** each panel keeps its own list of what to close, and the boat, the salts and the map are missing from some.
- **Test:** none.
- **Fix:** small (one "close them all" for every panel).
- **On your phone:** (b) works anywhere with one salt.

### 3.9 With a full bag, junk dropped to make room is picked straight back up. Severity 3. Fixed 2026-12-23, T182

- **Where:** `main.gd:2778-2798` (newest first), `main.gd:967-969`.
- **Steps:** with a full bag stand on an item, drop some junk there, step off and back on.
- **Cause:** the junk is the newest thing on the tile, so it takes the slot you made, and the item says "Bag full" again.
- **Way round:** drop the junk on another tile.
- **Test:** none.
- **Fix:** small (oldest first).
- **On your phone:** fill the bag at Odric, then follow the steps on any gear a monster drops.

### 3.10 The bag's Equip button is lit for a stone and does nothing. Severity 3. Fixed 2026-12-23, T182

- **Where:** `inventory_ui.gd:178-180`, `inventory.gd:274-276`.
- **Steps:** tap a stone in the bag, tap Equip.
- **Cause:** a stone goes into a ring in the Talents panel, not on the hero, but the button is lit for everything in the bag. Nothing
  there says where a stone goes or what it does.
- **Test:** none.
- **Fix:** small (put the button out and say "set it in Talents").
- **On your phone:** as the steps say.

### Unsure

All three hang on how the Godot engine itself behaves, which is not in this repository. One look on your phone settles each.

- **Two thumbs at once:** a tap on a potion or a ring while another finger is still on the glass may be lost (`hud.gd`'s rings are plain
  buttons fed by a mouse made from the first finger; `main.gd:1812`). Missing: the engine's code; the second reader is sure of its
  documentation. To see: hold a finger on the ground and tap the potion with another.
- **Android's Back:** in the APK, Back may close the whole game even with a panel open (nothing in the game handles it; Escape on a
  keyboard closes the panels, `main.gd:1805-1811`). Missing: the engine's own setting, which its documentation says quits. To see: in
  the APK, open the Bag and press Back.
- **A phone wider than 16:9:** the interface may sit in the left 80% of the screen, with a bare strip on the right (`project.godot`
  does not say how to fill a wide screen). The second reader leans to "no": black bars at the sides, and all is well. To see: are the
  skill rings at the picture's right edge?

### Not counted

- Odric's Mana Tonic and three salts are blank boxes in his shop with only a price (`shop_ui.gd:231`; `items/` has no picture for them):
  missing art, not a bug. T69's row in the archive already says so of the salts; the tonic is written down nowhere.
