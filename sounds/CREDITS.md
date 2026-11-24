# Sound credits

All sounds are CC0 (public domain), from OpenGameArt.org, or synthesised for this game by
`tools/gen_sounds.py`. Converted to mono OGG Vorbis. File names are slots: `<id>_<n>.ogg`.
Combat sounds (T39) are trimmed to 1.5 s at most and faded out.

| Slot files | Source file | Pack | Author | Page |
|---|---|---|---|---|
| swing_1–3 | battle/swing, swing2, swing3 | RPG Sound Pack | artisticdude | https://opengameart.org/content/rpg-sound-pack |
| cast_1–2 | battle/spell, magic1 | RPG Sound Pack | artisticdude | same |
| cry_skeleton_1–3 | NPC/shade/shade1–3 | RPG Sound Pack | artisticdude | same |
| cry_hollow_mother_1–3 | NPC/ogre/ogre1, ogre2, NPC/giant/giant1 | RPG Sound Pack | artisticdude | same |
| death_hollow_mother_1–2 | NPC/giant/giant4, giant5 | RPG Sound Pack | artisticdude | same |
| boss_cast_1 | NPC/ogre/ogre4 | RPG Sound Pack | artisticdude | same |
| hero_hurt_1–3 | hurt_01–03 | 80 CC0 creature SFX | rubberduck | https://opengameart.org/content/80-cc0-creature-sfx |
| cry_1–3 | grunt_01–03 | 80 CC0 creature SFX | rubberduck | same |
| death_1–3 | hurt_04, hurt_05, monster_01 | 80 CC0 creature SFX | rubberduck | same |
| cry_fox_1–2 | barking_01–02 | 80 CC0 creature SFX | rubberduck | same |
| death_fox_1–2 | cute_02, cute_04 | 80 CC0 creature SFX | rubberduck | same |
| hit_1–3 | hit_01–03 | 100 CC0 SFX | rubberduck | https://opengameart.org/content/100-cc0-sfx |
| death_skeleton_1–3 | wooden_01–03 | 100 CC0 SFX | rubberduck | same |
| boss_cast_2 | slam_03 | 100 CC0 SFX | rubberduck | same |
| level_up_1–2 | bell_01, bell_02 | 100 CC0 SFX | rubberduck | same |

## Town, ambience and effects (T40)

Built by `tools/gen_sounds.py` (it downloads the sources to `tools/.cache/sounds`). Recordings
are filtered, levelled and made into seamless loops; spot sounds get distance (dulled, a little
echo). The synthesised ones have no source: original sounds made in code.

| Slot files | Source file | Pack / page title | Author | Page |
|---|---|---|---|---|
| harbour_1 | wave_01–04 (alkai beach), laid over a synthesised sea wash | Beach Ocean Waves | qubodup (from jasinski, Freesound, CC0) | https://opengameart.org/content/beach-ocean-waves |
| woods_1 | amb_morning | AMB Morning Sounds (Perfect Loop) | Kresiek The Furry | https://opengameart.org/content/amb-morning-sounds-perfect-loop |
| wind_1 | windy_ambiance | windy ambient noise | Some Weirdo | https://opengameart.org/content/windy-ambient-noise |
| crickets_1 | crickets-oneloop | Crickets Ambient Noise - loopable | Wolfgang_ | https://opengameart.org/content/crickets-ambient-noise-loopable |
| cave_1 | dungeon_ambient_1 | Loopable Dungeon Ambience | JaggedStone | https://opengameart.org/content/loopable-dungeon-ambience |
| hearth_1 | fire | Fireplace Sound loop | PagDev | https://opengameart.org/content/fireplace-sound-loop |
| gull_1–5 | Seagull Ambient 1, 4, 5, 6, Seagull Big Ambient 2 | Solo Seagull Sound Effects | Rango Mango | https://opengameart.org/content/solo-seagull-sound-effects |
| anvil_1–2 | blacksmithhammer (one blow, arranged into strokes) | Blacksmith's Hammer | VishwaJai | https://opengameart.org/content/blacksmiths-hammer |
| anvil_3 | forger | Hammer on anvil | themightyglider | https://opengameart.org/content/hammer-on-anvil |
| dog_1–2 | dog_barking_mono (dog_2 pitched down) | Dog Barking (mono) | HaelDB (CC0 of its CC0/OGA-BY choice) | https://opengameart.org/content/dog-barking-mono |
| clink_1–3 | glass_01, glass_02, dishes_01 | 100 CC0 SFX | rubberduck | https://opengameart.org/content/100-cc0-sfx |
| door_2 | door_01 | 100 CC0 SFX | rubberduck | same |
| coins_1–3 | inventory/coin, coin2, coin3 | RPG Sound Pack | artisticdude | https://opengameart.org/content/rpg-sound-pack |
| pickup_1–2 | inventory/cloth, cloth-heavy | RPG Sound Pack | artisticdude | same |
| door_1 | world/door | RPG Sound Pack | artisticdude | same |
| chant_1 | synthesised: a modal line sung in unison and an octave below over a D–A drone, in a long cave echo | — | this game | — |
| murmur_1 | synthesised: seven pairs of made-up voices taking turns, far off | — | this game | — |
| crowd_1 | synthesised: murmur_1 laid three times over itself, dulled, in a room's echo (the tavern) | — | this game | — |
| bell_1–2, shipbell_1 | synthesised bells (eleven split partials), heard across town | — | this game | — |
| owl_1–3 | synthesised hoots (a tawny-like call, a single hoot, a deeper owl) | — | this game | — |
| drip_1–3 | synthesised water drops in a cave echo | — | this game | — |

## The inn's pianist (owner request, 2026-11-20)

Built by `tools/gen_sounds.py piano`: Joth's two solo-piano loops, each played twice with its
last bars faded and a rest after it, as one 2-minute loop with a little room reverb. Played by
the Tarred Gull's piano (a `"loop"` sound spot in `data/maps.gd`).

| Slot files | Source file | Pack / page title | Author | Page |
|---|---|---|---|---|
| piano_1 | JRPG Piano.mp3, JRPG2 Piano.mp3 | JRPG Piano; JRPG2 Piano | Joth | https://opengameart.org/content/jrpg-piano, https://opengameart.org/content/jrpg2-piano |

## The province's countries (T68)

All synthesised by `tools/gen_sounds.py` (no recordings): `heath_1` (wind and dry grass), `marsh_1`
(water in reeds and a frog chorus), `barrows_1` (a cold low wind with a thin whistle), `lark_1–2`,
`curlew_1–2`, `crow_1–3`. The far bell reuses `bell_1–2` at a low volume (`farbell`).
