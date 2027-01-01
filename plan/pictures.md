# The owner's pictures

Read when your card names a picture, or makes anything with a design of its own (a figure, creature, armour, helmet, weapon, set piece): **its picture comes before any model** (`plan/art.md`, "Art cards"). The owner makes them with an image generator, a few a day.

**Where they are.** On a private page of the owner's, "Mir Reborn picture board" (slug `06b71e25-7a56-48d0-90d3-98d3e7327eb1`, on claude.ai; nobody else can open it). A session with the `claude-artifacts` tools fetches one with `read_file` (the slug,
`path` the file's name): it is shown and saved to disk. Without those tools, work from the notes named below, or ask the owner to attach it.

- **Reference only, never committed:** this repository is public (`plan/art.md`, "Art cards"). What is built from one is our own render. They are full size, JPEG; the owner has the originals.
- GitHub takes no picture as a release file from a session (tried 2026-12-29: its connection passes JSON alone), so `art-sources` cannot hold them unless the owner attaches them there.
- **A new picture:** save it as `<subject>-<view>-<n>.jpg`, publish it to the page with `publish_files` (`base_version` from `get_artifact`; the other files stay), show it in `index.html` and take its prompt off the list there, then a row here and what it
  shows where its notes are, in words, sizes and colours.
- Not there: the weapons' (T198), the mill's (T194), the chapel's (T205) and the Veteran's pictures came before the page. Their cards and `GEAR.md` hold what they show.

| File | Shows | For | Its notes | Stands |
|---|---|---|---|---|
| `vael-front-1.jpg` | Vael as a barrow queen, front | T209 | `plan/later.md`, "The two bosses' own looks" | follow it for the face, the antlers, the collar and the bone belt |
| `vael-side-1.jpg` | the same, side | the same | the same | follow it for the hem and the sleeves |
| `vael-back-1.jpg` | the same, from behind | the same | the same | follow it for the hair and the antlers' spread |
| `old-ember-side-2.jpg` | Old Ember, a burnt vixen with seven tails | T210 | the same | the one to follow |
| `old-ember-side-1.jpg` | the same with one tail | T210 | the same | the coat seen closer; the one to give Meshy if her body must come from there |
| `armour-hollow-sellsword-front-1.jpg` | the Sellsword in plates over a hide coat | the Hollow Deep's armour | `GEAR.md`, "The direction now" | the plates and the pose are right; a paler coat is wanted |
| `sheepfold-1.jpg` | a ruined fold on a moor | a second pass on T190's fold | below | T190 had built its fold before the picture came |

**How to ask.** One prompt a thing, short, on the page with a Copy button: what it is, its parts from the top down, what it is made of and how it has aged; then the views, the plain mid-grey ground, "soft daylight, real photograph. No glow, no text."
A loose object (helmet, weapon) is asked for three times in one wide picture, front, side and behind, so its views agree and the owner makes one; cut it in three for Meshy. A figure is a file a view. Take a prompt off the page when its card is done.

**Asked for next, in this order** (the prompts are on the page, each with a Copy button): the four helmets (T219, 2027-01-01); the Sellsword in pale sealskin; then the Ashcaller's and the Saltbinder's armour. (Vael's second front and the way out of a
dungeon came off the page on 2027-01-01: both are built, T209 and T191.) The owner is making the lit depths under the dungeons'
drop-offs of their own accord (2026-12-31): T214, its prompt on the card.

## The sheepfold

T190's fold is a ring of the kit's fallen rocks (`talus_`, `crest_`, `outcrop_`) with hurdles in its gaps. The picture's is a wall somebody built. For that the kit needs loose pieces of low dry-stone wall (runs, a corner, a broken end, a gate's end);
`dyke` in `tools/chapel.py` already builds such a wall for the chapel's graves. What to take from the picture (sizes by eye):

- *The fold:* four dry-stone walls in a lopsided diamond on our own camera's lines, 8 to 10 tiles a side, no two sides as long, about 1.1 m high and never level: whole at the back corner, down to half along the back right,
  fallen out into a fan of stones at the left corner. One gate gap a tile wide near the corner toward the camera, a squared post of stones each side, three flat slabs for its sill.
- *The track* never enters: it comes up from the lower left, two ruts with grass between, bends right round the fold's near and right sides and goes off thin toward the skyline. Only a worn patch of bare earth joins it to the gate.
- *One bare thorn* stands in the left corner, its roots in the wall: the one tall thing for screens round, so it is what the walker sees first.
- *The litter:* fallen stones thick at the wall's outer foot and by the gate, thinning within 3 or 4 tiles; two or three alone inside. Short grazed grass in and close round the fold, a tuft of pale rushes at the back corner. Heather and
  bracken keep off it, in big separate patches with open grass between, bracken in one mass and heather in the next, never mixed evenly.
- *Colours* (shade, middle, light): wall `#37312b` `#60584d` `#88806e`, its capstones greyer `#8f8986`; track `#544b3b` `#706452` `#938075`; bracken `#432d26` `#5f4338` `#7e5c4d`; heather `#322620` `#4c3b33` `#6c5549`; grass `#5b523b` `#72694b` `#8a8063`.
