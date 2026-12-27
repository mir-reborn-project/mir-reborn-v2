# The party (owner, 2026-12-27)

What T201 to T204 share. The owner asked "How hard would it be to have other heros play with you in the dungeons? Simulating a group raid or guild run?", then: "Write the card for it but I think that the
dungeons should be a group activity to complete at any stage. We could have it that you have to ask the tavern keeper to organise the party for you. If you ask him to set uo the group he gives you his word that they
will be waiting for you." The day before, of loot: "the game should be playable but hard with a blue weapon", and "an exercise in nostalgia with a modern twist".

- **What it means.** From the first floor of the Warrens to Vael, a dungeon is made for four: the hero and three others the game plays. The town, the province and the road stay a game for one. Nobody is stopped at a dungeon's
  mouth: alone he can fight on the first floors with care, but finishing is a party's work. A party in blue gear (what a dungeon's own chests give) finds it hard and can do it.
- **In turn, T201, T204, T202, T203.** All four change `main.gd`, `monsters.gd` and `crew.gd`. T201 writes `.claude/rules/party.md`: the others read it first. The numbers come last: they can only be weighed with a party that fights
  properly and a death that costs something. The chapel where the dead wake is T205, a card on its own: T204 does not wait for it.
- **Death** (owner, the same day, to a first draft where the fallen got up after the fight): "No, I like the wow resurrection graveyard. Hero respawns there. Need a church and some kind of salt priest. Heros have to wait for the bot
  player to run back to them from the area. They wont actually run through saltmere but whatever the run would be is the time that it takes for the npc to spawn in the 1st floor. If the dungeon has respawned the hero and remaining npc
  will have to track back and meet them at the entrance. A message in the chat would update where the npc is running. Wiping in raids and guild runs has to have a penalty or the game is a button smashing easy mode."
- **What there is already** (read 2026-12-27):
  - `crew.gd`: up to six followers who walk round walls, come through stairs, pick a foe, strike, are struck and fall, draw foes off the hero, make way for him. Build on it; don't write a second one.
  - `abilities.gd` never touches the hero: `use(id, tile, monsters, target)` only answers whom to hit. What is tied to him is `main.use_ability` (mana, ranks, stones, kill power, words).
  - The hero sets: three classes, man and woman, four outfits, and the weapons. A party needs no new art.
  - Nothing within 6 tiles of a first floor's stair (`floors.gd`): a safe place to wait.
- **What is wrong today, measured twice.** Old Ember falls in 6 to 16 s and Vael in 6 to 10 s to one hero (`plan/gates.md` "Length", T186; `GEAR.md` "How hard the bosses are", `tools/boss_try.gd`, where a bot in no gear at all, standing
  still, did not die). So with T201 alone the dungeons are easier still, until T203. Say so whenever a build goes up.
- **Limits.** A body and its weapon are about 15 MB on the phone (`GEAR.md`): three are about 45, over the dungeons' 30 to 34 and under the 100 allowed; the town stands at 65, so **the party is never drawn in the town or the province**.
  The Warrens draw 310 calls of 400. Measure both with the worst case: a Saltbinder with the Captain and five sailors, and the three.
- **Four on a phone's screen.** The hero, and the warning under his feet, are found at a glance, always (the Lookout judges it). The others' spells and numbers are fainter than his.
- **Not here:** other people online (servers and accounts: not this game), loot and sets (the owner has not decided: `GEAR.md`), bosses that come back stronger, hiring for the province.
- Names and lines are placeholders for the owner to change; Marta speaks as the town does (`data/chatter.gd`: rude and fond).
