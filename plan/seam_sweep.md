# The seam sweep: where Saltmere's joins show (owner request, 2026-12-22)

The owner's standard: **"AAA seamlessness on a 20 year old art style."** The dark, gritty, pre-rendered look is the goal; the
fault is anything that shows how the map was put together. Written for the seams pass at Gate 17. **The sweep
itself changed nothing in the game.** Saltmere only: no dungeon floor and no room was looked at.

- **The ten worst:** `tools/mockups/seam_sweep_worst.jpg`. **Every fault on the map:** `tools/mockups/seam_sweep_map.jpg` (the
  number on a marker is the heading below).
- **How it was done:** 167 in-game photographs cover the whole map. Eight reviewers looked at every one and listed 233 faults.
  Four fresh reviewers then judged each from a second photograph at play zoom, from ground he can walk to, and tried to prove it
  wrong: **223 real, 6 wrong, 4 that no player can see** (at the end). 39 of the real ones are the same fault as another.
- **How bad:** 1 ruins the place (61), 2 noticeable (117), 3 only if you look (45). A heading's three numbers are 1 / 2 / 3.
- **Places** are `x:y`. **"Tried"** means a scratch copy of the game was changed and photographed before and after. Any other
  fix is an idea, and says "Not tried" where it matters.
- The photo tools are in `tools/seam_sweep/` (its README says how), so a fix can be photographed from the same spots.

**Cards since Gate 17:** which card has which cause, and how a fix is judged, is in `plan/cards/group_seams.md`.

## What to do first

**The four small fixes are done** (owner request, 2026-12-22): the holes in the ground (5), the black heather (15), the gaps
above the blocks (8, in part) and the stray cubes (1). The faults they cleared are still listed below, as they were found.

The big one left is the crags in the rendered rock kit (1 and 8); the land carried on past the map's edge (3) is done (T175).

## The causes, worst first

The order is a rough measure: a fault counts 4, 2 or half for bad 1, 2 or 3, and three times that if a player sees it on one of
five walks from the plaza (the Warrens, the Hollow Deep, the mill's yard, the west woods at 80:150, the marsh at 200:215).

| | Cause | Faults | 1 / 2 / 3 | Seen on a walk | Fix |
|---|---|---|---|---|---|
| 1 | Rock blocks | 25 | 20 / 5 / 0 | 5 | small for the lone cubes, then a card or two |
| 2 | The town | 23 | 1 / 12 / 10 | 13 | small, one by one |
| 3 | The world's edge | 19 | 14 / 4 / 1 | 0 | a card |
| 4 | Cut-out ground edges | 18 | 0 / 12 / 6 | 11 | a card |
| 5 | Black holes in the ground | 8 | 4 / 4 / 0 | 4 | small |
| 6 | Flat plank bridges | 6 | 4 / 2 / 0 | 5 | a card |
| 7 | Water with no bank | 12 | 0 / 11 / 1 | 8 | a card |
| 8 | Cliff faces | 16 | 8 / 4 / 4 | 2 | small for the slits, then the rock kit's card |
| 9 | Broken streams | 9 | 4 / 5 / 0 | 4 | small to a card |
| 10 | Trees on discs | 8 | 2 / 5 / 1 | 5 | small art card |
| 11 | Shadows | 18 | 0 / 12 / 6 | 4 | a card |
| 12 | Repeated litter | 12 | 0 / 12 / 0 | 3 | small, then an art card |
| 13 | Copied mounds and posts | 11 | 0 / 8 / 3 | 5 | an art card |
| 14 | The coast | 17 | 1 / 10 / 6 | 1 | an art card |
| 15 | Black heather | 6 | 2 / 4 / 0 | 2 | small |
| 16 | The Warrens' mouth | 5 | 0 / 2 / 3 | 5 | a card |
| 17 | The mill | 5 | 1 / 2 / 2 | 2 | an art card |
| 18 | Empty ground | 5 | 0 / 3 / 2 | 0 | a card |

## 1. Rock blocks: 25 faults (20 / 5 / 0)

Bare grass-topped cubes, alone or in saw-tooth rows, where there should be crags.

- **Cause:** The province's crags are still `^` blocks: one cube a tile, one side photo (`rock_side`). The rendered rock kit stands on the coast and at the dungeon mouths only.
- **Cheapest fix (small for the lone cubes, then a card or two):** Lay the rock kit's faces along the scarps. First and small: take out the lone cubes by the town, on the beach and on the heath (`tools/gen_world.py`), which are stray crag tiles.
- **Already on a card or list:** Later, "The rock kit in the province"; T129b moves the two cubes by the north-east gate.
- **The 32 stray clumps are out, 2026-12-22** (the small fixes): `gen_world.py` lays each back to the turf round it, its scree too. They stood at (one tile of each; its size when over one): 234:10, 236:11, 238:12, 240:13, 236:20 (3), 109:21, 160:86 (2), 165:86, 183:90, 57:100 (2), 58:103 (3), 134:103, 136:105, 129:106 (3), 136:107, 132:108 (3), 136:109, 128:116, 89:130 (4), 139:130, 115:131 (2), 120:132 (4), 144:134, 141:135, 144:137 (2), 190:147, 93:177, 138:188 (4), 144:190 (4), 158:197 (4), 147:209 (4), 220:242. All were looked at: none held up a face.

- **139:189** (1) Bare cubes of rock with sharp corners, a gravel lid and a dripping grass trim stand on the open grass like toy blocks (one of them inside the town by the east gate), each with a flat see-through diamond for a shadow. Also 145:191, 93:177, 148:210, 158:198. `A4-2`
- **145:138** (1) Each lone cube hangs above a pure black hole with a gap of ground between them, and throws a hard-edged blue-black box of shadow that doesn't touch it. Also 141:135, 139:130, 144:134, 136:105 and 4 more. `A5-4`
- **190:147** (1) A single bare stone cube, one tile wide and grass-topped, stands alone on a gravel patch in the open heath, with a hard geometric shadow. `A7-3`
- **88:129** (1) Piles of bare cubes sit in the burn's bed: the water runs in behind one stack, comes out at its foot with no fall, and slides past another. Also 87:127, 88:126, 85:126, 89:130. `A3-4`
- **220:242** (1) A single bare mossy stone cube stands on the beach right behind the wreck's stern, throwing a perfect grey diamond of shadow on the sand. Also 221:241. `A8-3`
- **165:86** (1) Bare grass-topped cubes stand alone on the heath right beside the Warrens' rendered rocks, one of them jammed against a limestone pillar and another out in front of the cave wall. Also 161:87, 183:90. `A6-9`
- **55:87** (1) The beck's west bank is a broken line of single grass-topped cubes with gaps between them; they stand proud of the moor behind and look like crates set down on the bank. Also 53:84, 56:91, 57:94, 57:100 and 3 more. Same: 55:91. `A2-3`
- **210:56** (1) The foot of the south scarp is a saw-tooth row of identical one-tile cubes with flat grass tops and square stone sides, not a rock face; at its east end the row runs straight in under the mill's roof. Also 189:79, 194:76, 196:72, 199:68 and 5 more. `A6-2`
- **141:58** (1) The whole east scarp is edged with grass-topped cubes one tile big, in one or two saw-tooth rows with gaps, standing free of the cliff behind them. Also 144:64, 143:65, 141:52, 138:50 and 7 more. Same: 20:130, 131:119. `A5-2`
- **242:39** (1) Round the waterfall loose cubes hang on the cliff at random, singly and in twos and threes, some with black beneath them, resting on nothing. Also 229:39, 226:42, 229:42, 231:42 and 2 more. `A6-11`
- **40:13** (1) The cliff front is a row of bare square blocks, each one tile wide and about a man high, stepping along in a saw-tooth instead of reading as crags. Also 93:11, 89:11, 66:8, 65:13 and 10 more. `A1-2`
- **134:12** (1) Beside the Hollow Deep's crag a plain square-cut block wall runs across the finished rock and slices off the foot of the ivy-covered spire; the two look like different games. Also 128:11, 133:18, 134:23, 131:9. `A1-9`
- **205:9** (1) The rock outcrops on the high heath are long zigzag walls of bare one-tile cubes with moss-green tops, the same height everywhere, standing on burnt rust ground like building blocks. Also 180:15, 193:11, 199:14, 207:6 and 6 more. `A6-5`
- **207:6** (1) The space between the two rows of cubes is empty black: the map has no ground or rock top there, so each outcrop is a hollow ring round a hole. Also 193:11, 206:4, 216:6, 227:14 and 1 more. `A6-6`
- **76:5** (1) Single cubes and small clumps of two or three stand alone in the black, joined to neither the cliff in front nor the plateau behind. Also 35:9, 34:8, 16:14, 85:5 and 3 more. `A1-5`
- **145:4** (1) Grass-topped square blocks in broken rows and loose lumps stand between the pass and the burnt heath, with black gaps between them and no rock to belong to. Also 143:7, 141:6, 149:0. `A1-10`
- **91:5** (1) Short runs of blocks hang off the plateau's lip with nothing beneath them; their flat bottoms show and the stretched face or black passes behind. Also 97:6, 102:7, 106:8, 20:13 and 2 more. `A1-4`
- **43:125** (1) The foot of the south scarp is a row of bare one-tile cubes with flat tops and a saw-tooth front, standing away from the slope behind them like a broken wall instead of being the hillside. Also 17:132, 20:130, 24:129, 32:127 and 11 more. `A2-2`
- **188:79** (2) The Warrens' sculpted limestone stops and a row of plain cubes starts hard against it: two kinds of rock that share no height, colour, texture or light. Also 186:77, 165:86. `A6-20`
- **109:21** (2) One bare grass-topped cube stands against the end of the Hollow Deep's crag, a tile wide with sharp corners beside finished boulders. `A1-12`
- **89:11** (2) Every block and wall wears the same face: the same short dark dashes and the same smoky band along the bottom, repeating each tile for the length of the cliffs. Also 40:13, 26:15, 107:14, 134:12 and 1 more. `A1-24`
- **111:8** (2) The terraces above the Hollow Deep are flat slabs with square corners, one-tile notches and long rectangular slots sunk in their tops. Also 113:11, 103:17, 118:10, 105:12 and 1 more. `A1-23`

## 2. The town: 23 faults (1 / 12 / 10)

Small things in the best place on the map: the rampart's shaded side and shadow go pure black, sea shows inside the boats, cobbles float at the quay's stair.

- **Cause:** A collection, not one cause: each is its own.
- **Cheapest fix (small, one by one):** The rampart's black first: it runs round the whole town.
- **Already on a card or list:** in part: Later, "Town polish". The wall has a card of its own since 2026-12-28, T206; the rest is T189.
- **Fixed 2026-12-28, T206:** the town's wall made again (156:204, 91:244, 129:199, 127:196, 110:197, 92:206, 126:198, 113:198, and 92:242 of the
  doubtful ones): boards that read in the shade, an earth ditch, a bank in the meadow's grass, 39 looks, shore ends that break down into sand and stones.
  What stays, the art lead's: the ditch is narrow and even, the bank's width varies little. The other faults below are T189's.
- **Fixed 2026-12-29, T189:** the boats closed and unlike (126:245, 125:243), the rowing boats heeled in their own sand (109:242), slabs at the quay
  stair's foot (125:242), the quay's ends in broken stone and its arms with a face (139:241), a strand under the harbour cottage (145:237), the houses'
  shaded sides, lean-tos and log piles (110:231, 137:228), the thatch, its eaves and valley (144:236, 137:223), the chimneys (95:239), the wheat
  (97:206), the lamp (110:228), the lighthouse's stair and corner (164:257, 157:253). What stays: the lighthouse's jetty stair (164:257) is joined and
  its beams read as wood, but it is still dark on dark rock (the art lead, 5/10, before a last lightening, not yet reviewed); the inside of the L-shaped
  houses' corner is near black; the lighthouse rooms' walls step a whole tile at the corners (`thin_parts` in `world.gd`, not started); the kit's
  four houses not in the town keep their old pictures.

- **156:204** (1) A solid black band about a tile wide runs along the ground beside the rampart, with a strip of sunlit bank between it and the wall, so it reads as a bottomless trench instead of the wall's shadow (roots and stones even show lit on top of it). Also 157:201, 156:215, 156:221, 156:223 and 3 more. `A4-1`
- **110:231** (2) The shaded sides of the inn's low annex and of the lean-to sheds are solid black with no boards or stones, so they read as holes in the houses. Also 128:213, 147:231. `A4-24`
- **125:243** (2) The two fishing boats in the harbour are the same boat twice, side by side, with the same net, floats and coil in the same places. Also 132:240. `A4-30`
- **109:242** (2) The beached rowing boats don't settle in the sand: a flat cut bottom, stubs poking out under the hull, and an oval stain for a shadow that spreads the wrong way, across sand, foam and paving alike. Also 117:241, 99:242. `A4-31`
- **137:228** (2) A black slatted thing with jagged edges leans by the house doors, the same one each time, with no wood to be seen in it. Also 95:239, 104:237. `A4-25`
- **144:236** (2) The far slope of this thatched roof is a blank tan sheet with a white stripe along its edge, and its near slope is stretched until the straw looks like planks. Also 121:215, 95:239. `A4-27`
- **145:237** (2) The corner of the harbour house stands straight in the sea: the shoreline runs in under its wall with no footing, bank or foam against the stones. Also 143:238. `A4-9`
- **91:244** (2) Where the rampart's grass bank reaches the shore it is cut off along a ruler-straight line, bright green on one side and beach or open sea on the other. Also 156:236. `A4-10`
- **129:199** (2) The rampart's bank is a brighter, smoother green than the meadow and meets it in a ruler-straight line, like a strip laid on the grass. Also 138:200, 105:198. `A4-28`
- **127:196** (2) Behind the north wall the shadow at its foot is broken by the same bright square-cut patch of grass again and again, one at the joins between wall pieces. Also 129:196, 133:196, 135:196, 141:196 and 8 more. `A4-11`
- **97:206** (2) The wheat grows in clumps exactly one tile big, each a neat diamond with bare soil round it, so the fields show the grid. Also 94:205, 97:207, 117:202, 118:207. `A4-15`
- **110:197** (2) Under every gate's beam hangs a flat brown strip with a drawn black outline, and on the north gates a plain black slab beside it, so the gateway looks half filled with cut-out shapes. Also 109:197, 149:197, 153:226, 91:228 and 1 more. `A4-12`
- **92:206** (2) The rampart's shaded side is pure black with only the rails showing, no boards at all, and its bottom edge jumps in a notch at every post, while the sunny side shows every plank and lashing. Also 92:200, 90:215, 92:238, 155:206 and 2 more. `A4-4`
- **125:242** (3) At the foot of the quay stair a scrap of street cobbles lies at sea level with foam round it, so a man seems to stand on a piece of road floating in the harbour. `A4-7`
- **110:228** (3) A street lamp's stone foot sits on the top edge of a black block at the inn's side instead of on the street, so the post seems to grow out of a wall. `A4-23`
- **126:245** (3) Sea water shows inside the moored fishing boats, along the near side and in the bow, because the floor stops short of the hull. Also 123:246, 132:240. `A4-8`
- **137:223** (3) On the L-shaped thatched houses the two roof slopes meet in a plain straight line where the straw suddenly changes direction, and the ridge cap stops dead against it; no valley is thatched in. Also 96:221. `A4-26`
- **139:241** (3) The quay's right arm is only a flat strip of coping with no wall face, meets the front wall in a hard corner, and is sawn off square in the water; at the other end the last capstone tips into the sea over a black gap. Also 134:235, 131:232, 118:244. `A4-6`
- **95:239** (3) The chimneys are closed boxes with no opening on top, and some are clad in what looks like the roof boards. Also 104:237, 121:215. `A4-37`
- **126:198** (3) The same black wire-like root and the same dark sprigs repeat on every piece of the rampart's bank. Also 132:198, 138:198, 144:198, 101:198 and 1 more. `A4-29`
- **113:198** (3) The gate's right leaf hangs clear of its post, with daylight and road showing through the gap where the hinges should be. Also 152:199. `A4-39`
- **164:257** (3) The stair from the ferry landing up to the lighthouse is a black strip with a few thin lines, so the landing and the walkway don't seem joined. `A4-40`
- **157:253** (3) At the lighthouse's near corner the shaded side of the base stands out past the sunlit side, leaving a thin bright blade of wall up the corner. `A4-22`

## 3. The world's edge: 19 faults (14 / 4 / 1)

The world stops at a low wall of cubes, or at nothing, with pure black beyond: the whole west, north and east sides.

- **Cause:** The land's mesh ends at the map's last tile. The sea already runs on 64 tiles past it (`world.gd` `sea_past`); the land does not.
- **Cheapest fix (a card):** Carry the land on past the edge as the sea is: a band of the same ground and trees no one walks on, fading into dark or mist, and rendered crags in place of the kerb. Not tried, and its cost in draw calls not measured.
- **Already on a card or list:** T175.
- **Fixed 2026-12-24, T175:** the land runs on 24 tiles past the west, north and east edges and fades into the dark over the last 12; the cubes are
  gone (969 to 0), the cliffs, the sea cliffs and the pass's road run on. What stays: he is stopped at the edge's tiles with nothing in his way
  where the growth opens (the card's "gaps he can see through but not walk").

- **253:230** (1) The kerb breaks off: one cube stands alone, the next sits about four cube-heights lower, and in the gap the grass smears dark and ends in a torn black edge. Also 255:231, 253:235. `A8-2`
- **255:192** (1) The whole east side of the green slope ends in a one-tile-wide kerb of square stone cubes, stepped like a staircase, with pure black behind it. Also 253:183, 255:198, 252:203, 252:209 and 2 more. `A8-1`
- **255:243** (1) At the south-east corner the sea stops along a ruler-straight diagonal with a white surf line breaking against pure black, and the land beside it stops too. Also 255:242. `A8-5`
- **255:123** (1) The heath stops at a wall and past it the screen is pure black: the world ends in nothing all down the east edge. Also 255:83, 255:104, 255:126, 255:146 and 1 more. `A7-1`
- **255:90** (1) The east edge is one row of identical cubes, each exactly a tile wide and stepping down one by one like a staircase, topped with bright mossy cobbles that belong to nothing else on the rust heath, with a seam down the face at every cube. Also 255:81, 255:98, 255:111, 254:126 and 3 more. Same: 254:47. `A7-2`
- **2:50** (1) The moor's west side is closed by a wall only about a man high with solid black right behind its top, so a third of the screen is empty where crags should rise. Also 2:5, 2:30, 2:57, 2:86 and 2 more. Same: 1:53, 2:70. `A1-8`
- **133:0** (1) At the pass the track and its boulders stop at a clean cut edge with solid black beyond, and the same edge runs on along the top of the heath: the world ends in nothing. Also 129:0, 137:0, 146:0, 156:0 and 1 more. Same: 28:0. `A1-7`
- **176:0** (1) The heath's north edge ends in a ruler-straight diagonal cut with pure black beyond it: no slope, cliff, mist or trees, and bushes and burnt trunks hang over the line. Also 162:0, 181:0, 187:0, 206:1 and 3 more. `A6-7`
- **2:198** (1) The world stops dead at a low one-tile-wide wall and everything beyond it is pure black, so half the screen is empty along the whole west edge. Also 2:140, 1:155, 1:182, 1:216 and 1 more. Same: 0:247. `A3-1`
- **1:224** (1) The west edge is a row of identical square blocks stepping down like stairs, each exactly one tile with its own grass-trimmed top and bare flat sides. Also 1:226, 1:223, 1:182, 1:188 and 2 more. `A3-2`
- **253:172** (2) Two tiles in from the east edge the wall covers all of the man but his head, and in this shot does not fade for him as other walls do. `A7-11`
- **60:0** (2) A turf mound sits half over the map's edge, its ring stones and two pebbles hanging in the black. Also 58:0, 57:0. `A1-30`
- **2:227** (2) The edge wall has a gap where the ground is sheared off in a slanting line straight into the black. Also 1:227, 1:132, 0:133. `A3-6`
- **252:110** (3) Small grey gravel scraps with hard edges are dotted along the foot of the edge wall, like leftovers of another ground showing through. Also 251:113, 252:115, 252:108. `A7-18`

## 4. Cut-out ground edges: 18 faults (0 / 12 / 6)

Where two grounds meet, the edge is cut like paper: lobes, islands and round holes, orange against green.

- **Cause:** The ground shader's wander makes one crisp line at one scale everywhere, and the dirt is far more orange than the grass it cuts.
- **Cheapest fix (a card):** Try the numbers first (`data/maps.gd` `splat`: `warp`, `warp_large`, `relief`; the shader's `softness`), and the dirt photo re-graded duller. Then grass tufts over road edges. Not tried.
- **Already on a card or list:** in part: Later, "Wild ground in Mir 3's mix" (the plants, not the edges).
- **Fixed 2026-12-29, T188:** the islands and rings came from a wander as far out as its bends were wide, so the border folded over itself: the big one is slow
  now, a middle one bends the rest, the loose grounds' weights run smooth through the map's corners, and the last half tile mixes at a tuft's size.
  The dirt is duller, tufts stand along the roads in clumps. Cobbles and planks keep their line. Left: the road that stops short of the north gate
  (112:176's second half) is the map's, not the edge's; the dark bank south of 164:235's beach meets the sea with little foam.

- **164:235** (2) Pale rings of sand with a hole of brown dirt in the middle turn up again and again along the shores, several with square, stepped edges. Also 151:258, 151:256, 147:235, 149:235 and 2 more. `A4-18`
- **112:176** (2) The road from the north frays out and stops in open grass about twenty tiles short of the town's north gate. Also 110:194. `A4-33`
- **196:198** (2) The orange earth of the road, the grass and the mud meet along hard scissor-cut outlines with loose islands and rings of one inside the other, and no worn or mixed strip between. Also 194:199, 208:195, 210:196, 205:200 and 2 more. `A8-24`
- **187:156** (2) Bright green grass meets the rust heath on a hard cut line with parallel finger-shaped notches and torn-off islands, like a ripped carpet, with no thinning or mixed ground between. Also 180:141, 183:145, 185:148, 172:129 and 4 more. Same: 212:33. `A7-9`
- **94:133** (2) Rust-brown ground, green grass and grey heath meet in crisp jigsaw outlines, some with tile-diamond corners, like camouflage paint. Also 95:134, 95:131, 97:132, 52:236 and 3 more. Same: 116:128. `A3-18`
- **232:239** (2) Where sand meets heath or mud it ends in little stair-steps and torn square tabs, and loose square scraps of sand lie on their own (one under the bowsprit's tip). Also 231:237, 230:238, 191:244, 188:242 and 1 more. `A8-17`
- **153:96** (2) The road down the east bank breaks up into blotches of dirt and grass with cut-out edges, so you can't tell where it runs. Also 151:101, 148:103, 157:117, 159:117 and 1 more. Same: 80:230. `A5-14`
- **78:73** (2) The moor path is one flat bright orange with a cut-out edge against the pale grass, rounded lobes and round grass islands: a stencil, not a trodden track. Also 50:42, 44:46, 71:47, 78:64 and 3 more. `A2-12`
- **151:5** (2) Patches of ground meet at crisp cut-out edges: here burnt ground ends on the orange heath in straight sides and square corners, elsewhere gravel, mud and grass blobs look stamped on. Also 153:5, 124:27, 152:18, 5:113 and 1 more. `A1-22`
- **132:232** (3) The paving breaks off in smooth-edged blobs that slice through the stones, with loose islands of cobbles left in the dirt. Also 113:243, 113:240, 111:238. `A4-32`
- **153:236** (3) Scraps of foam line and grey sea-bed lie up on the beach like puddles with a white outline, not joined to the sea. Also 151:236, 159:236, 111:243. `A4-20`
- **167:236** (3) The wet sand ends in a straight-sided wedge against the black mud where beach meets river bank. Also 169:242. `A4-21`
- **217:243** (3) One dark patch of shingle, about two tiles across, lies on the pale sand at the tideline with a hard outline and nothing like it anywhere else on the beach. `A8-29`
- **179:27** (3) A small orange V with ruler-straight sides, the corner of one tile, is left in the middle of the burnt ground. `A6-36`
- **49:124** (3) An island of pale frosted moor grass and rust-red earth sits in the green wood below the scarp with a cut-out edge, matching neither side. Also 50:125. `A2-20`

## 5. Black holes in the ground: 8 faults (4 / 4 / 0)

Ragged pure black holes in the ground, at the ends of the bigger plank bridges and along the foot of the rows of blocks.

- **Cause:** `ground.gdshader` looks up each ground through a wandering offset. Where that lands in planks or under a block it finds no ground, and draws black.
- **Cheapest fix (small):** Tried in a scratch copy: when the wandering lookup finds under half a ground, use the straight one (it already does this for water). About four lines, 0 MB. It cleared all four places tried. The thin black tears between deck and water are not fixed by it.
- **Already on a card or list:** nothing.
- **Fixed 2026-12-22** (owner request, the small fixes): the shader falls back to the straight lookup. The thin tears between deck and water are left.

- **175:228** (1) Black holes gape in the ground at both ends of the plank bridge and along its edges, where path, mud, water and deck fail to meet. Also 169:227, 168:228, 169:229, 173:229 and 1 more. `A4-3`
- **164:161** (1) Black holes in the road at the foot of the plank bridge and black slits between its deck and the water; the bridge at the gorge has the same, with five holes round it. Also 165:159, 167:159, 166:162, 142:30 and 4 more. `A5-5`
- **162:127** (1) Jagged pure-black holes are torn in the ground at the ends and along the sides of the plank crossings, some of them out on the dirt a step away from the boards. Also 159:125, 163:127, 194:106, 196:105 and 9 more. Same: 207:102. `A7-4`
- **2:86** (2) Ragged pure black blots about half a tile wide dot the gravel at the foot of the walls, with pebbles lying over the black, and read as holes in the ground. Also 2:50, 2:95, 2:104, 2:113 and 17 more. Same: 33:130. `A1-14`
- **2:194** (2) Ragged pure-black holes are punched through the ground along the foot of the wall and cliff, some with pebbles hanging over them. Also 2:122, 2:126, 2:140, 2:162 and 7 more. Same: 145:60. `A3-10`

## 6. Flat plank bridges: 6 faults (4 / 2 / 0)

Bridges are a flat patch of floorboards on the earth: no thickness, rails or posts, and the river stops one side and starts again the other.

- **Cause:** A crossing is the ground `+`, a photo, with no water under it.
- **Cheapest fix (a card):** The bridge concepts already drawn (`.claude/rules/bridges.md`), as rendered pieces over running water; the plank bridge by the crossroads first.
- **Already on a card or list:** Later, "Bridges and waterways": your choice of which.
- **Fixed 2026-12-24, T178:** nine crossings have a rendered bridge over running water, the clapper at six and the logs at three (141:33, 83:143, 190:214, the crossroads' and the herders' way among them); 196:106 and 180:114 went with T172's land, and no scrap of planking is left. What stays for T179: the packhorse's and the trestle's planks (167:160, 171:228) and the thin tears along them.
- **Fixed 2026-12-25, T179:** the packhorse arch (167:160, 166:161) and the trestle (171:228) stand over running water, their ends on the banks; with them went cause 5's tears at both plank decks (164:161, 165:159, 175:228, 173:229).

- **196:106** (1) The plank crossings are wood texture painted on the ground: no thickness, rails or posts, boards that bend with the land, ragged or knife-cut ends, and stray one-tile scraps of planking left in the dirt further along. Also 201:103, 180:114, 184:112, 186:111 and 3 more. Same: 206:101. `A7-5`
- **141:33** (1) Both river crossings are bent planks lying flat on the ground, with no sides, posts or height, and the river stops in a rounded end on one side and starts again on the other instead of running under. Also 167:160, 166:161. Same: 83:143. `A5-6`
- **171:228** (2) The bridge deck is a flat sheet of planks with no thickness, rail or posts, and the river's foam climbs over its edges in ragged bites. `A4-13`
- **190:214** (2) Where the road crosses the creek there is only an hourglass-shaped scrap of planking lying flat in the dirt: no edge, no thickness, and earth, not water, on both sides of it. Also 189:213. `A8-6`

## 7. Water with no bank: 12 faults (0 / 11 / 1)

Water lies level with the ground behind one pale, torn-paper rim: no wet edge, no drop.

- **Cause:** The shore's look was made for the sea and is used on rivers, becks, the tarn and the marsh alike.
- **Cheapest fix (a card):** The Geographer's ladder (`world.md`), rung 2: a damp, darker band and a lip along rivers from the shore data the shader already has. 0 MB. Then rung 3: reeds and pebbles. Not tried.
- **Already on a card or list:** in part: Later, "Bridges and waterways".
- **In part fixed 2026-12-23, T192:** river and beck banks wander off the tiles, their pale rim is faint and the deep water is one dark middle over stones. The marsh, the tarn and the damp edge wait for T177.
- **Fixed 2026-12-24, T177:** fresh water has a damp, cut bank with a worn lip, brown shallows, rushes and stones; the tarn is peat-dark, the marsh's creeks mud-edged, the pale rim is the sea's alone. What stays: the hard edge of the standing stones' own shadow on the marsh pool (212:217, T188) and the mud's fingers in the grass round the springs (T188).

- **168:181** (2) The river's west bank goes in square steps, with sharp right-angled corners about a tile or two apart, instead of a curve. Also 169:185, 170:188. `A8-22`
- **166:166** (2) The river's far bank goes down in square one-tile steps like saw teeth, and the water ends in a pale rim laid flat against the mud with no sloping bank. Also 167:170, 166:173, 168:177, 161:150 and 2 more. `A7-12`
- **202:209** (2) Marsh water has no bank: every creek and pool is flat pale green with the same even light rim, cut hard against dark mud, with no wet mud, slope or reeds between. Also 213:217, 185:228, 198:231, 178:212 and 1 more. Same: 170:218. `A8-19`
- **148:61** (2) The Millburn has no banks: flat milky-green water with an even pale scalloped rim is laid level with the ground, the same outline the whole way, like a cut-out strip. Also 149:54, 152:63, 238:27, 240:21 and 4 more. `A6-18`
- **42:62** (2) The beck's banks jump between black mud and bright orange earth in hard-edged patches, and the mud round the pool at its head spreads in finger-like lobes cut straight against the grass. Also 47:64, 48:64, 91:113, 96:100 and 2 more. `A2-14`
- **146:56** (2) The river has no real bank: flat water meets the ground at a hard line that steps in and out a tile at a time, with the same pale torn rim all along both sides. Also 146:52, 147:60, 148:51, 144:40 and 4 more. Same: 49:212. `A5-7`
- **26:48** (2) The tarn's edge is a flat pale rim with a hard jagged outline, like torn paper laid on the mud; the water neither wets nor drops below its bank. Also 26:49, 36:53, 27:43. `A1-20`
- **138:22** (2) Below the gorge the water is stretched up the side of the bank in spiky points, so the river's surface tilts sideways up the slope instead of lying in its bed. Also 138:21, 139:27. `A5-9`
- **137:19** (2) The river's far bank is a row of pointed teeth, about one to a tile, where flat pale water is cut hard against the dark slope with no shore. Also 137:22, 138:16. `A1-18`
- **149:115** (3) The river's deep water shows as separate round blue smudges a few tiles apart, not one channel down the middle. Also 147:108, 148:112, 150:117, 152:122 and 2 more. `A5-20`

## 8. Cliff faces: 16 faults (8 / 4 / 4)

Cliff faces torn open by black slits and pits, the rest of the face smeared into stripes.

- **Cause:** Two faults. The slits are the holes bug (5). The gaps above the blocks: a raised edge's skirt stops at the block tile's own height, but the block is drawn at the height of the floor in front (`world.gd` `skirt`, `piece_lift`). The pits between two rows of blocks have no ground at all.
- **Cheapest fix (small for the slits, then the rock kit's card):** Tried in a scratch copy: the holes fix plus two lines in `skirt` close most of the moor's south scarp and part of the river gorge's. The Ember scarp and the pits in the north stay black, and the stripes stay: those need the rock kit's faces.
- **Already on a card or list:** Later, "The rock kit in the province".
- **In part fixed 2026-12-22** (the small fixes): the slits and most of the gaps above the blocks on the moor's south scarp and by the river. What stays needs the rock kit.

- **140:59** (1) The moor's east cliff is a black gulf: most of the drop between the moor's edge and the river path is pure black, with ragged strips of cliff hanging in it. Also 139:53, 141:64, 142:68, 137:42 and 2 more. `A5-1`
- **192:72** (1) Where the high heath falls away, the ground texture is dragged down the drop in long vertical streaks and spikes, orange, black and gravel side by side, so the scarp looks like melted cloth and not rock. Also 181:74, 187:72, 213:50, 215:45 and 2 more. `A6-4`
- **208:55** (1) The scarp's face has big pure-black gaps in it: tall black wedges and slots with nothing inside, some wider than a tile, between strips of smeared ground. Also 200:64, 203:59, 193:71, 213:50 and 2 more. `A6-3`
- **86:6** (1) Between the front row of cliff blocks and the plateau behind there is no rock or ground at all, only pure black, so the cliffs stand round an empty pit. Also 56:14, 77:6, 99:8, 46:11 and 5 more. `A1-1`
- **44:121** (1) The scarp's grass and earth are dragged into long vertical streaks, with sharp pale wedges and straight seams one tile apart down the slope. Also 42:123, 43:122, 47:119, 49:117 and 2 more. `A2-10`
- **41:125** (1) The moor's south scarp has pure black holes in its face: one about two tiles wide right under a grave post, and a dozen tall black slits with torn edges along the rest of the slope. Also 35:127, 38:126, 44:122, 45:120 and 10 more. `A2-1`
- **12:132** (1) The earth slope behind the cubes is a stretched smear of gravel torn open by tall black holes. Also 10:134, 13:132, 15:131, 3:131 and 2 more. Same: 141:69. `A3-5`
- **86:5** (1) The high face behind the blocks is the plateau's grass and gravel stretched straight down in smeared stripes, torn into hanging strips with black slots between them, like a ragged curtain. Also 23:12, 28:8, 22:13, 64:8 and 5 more. `A1-3`
- **201:176** (2) Where the heath meets the steep grass, brown earth runs down the slope in long stretched drips and one stray oval, like spilt paint. Also 203:177, 200:176. `A8-23`
- **96:12** (2) On the slope up to the cliffs the grass and gravel are pulled into long slanting drips, the ground's pattern plainly stretched down the hill. Also 94:12, 91:13, 39:14. `A1-21`
- **135:7** (2) The way out through the pass goes over a lip and straight down a sheer face, the orange track and gravel smeared into long vertical stripes, so it reads as a dirt wall and not a road or a rockfall. Also 131:8, 136:7, 138:8, 139:11 and 1 more. `A1-6`
- **186:170** (3) Across the grassy slope the ground smears into sideways streaks in a clear-edged band, and the flowers, pebbles and plants on it are stretched tall and thin. Also 180:172, 195:172, 197:170. `A7-16`
- **156:95** (3) On the steep part of the east bank the grass and dirt are stretched into streaks along the slope. Also 155:96, 156:78, 155:74. `A5-21`
- **114:1** (3) The plateau's grass changes from lit to dark along one straight upright line where it starts to slope down to the pass. `A1-35`
- **27:126** (3) A patch of moor grass is stranded on the brown slope as a hard-edged slanted strip, its blades smeared downhill. Also 22:126. `A2-17`

## 9. Broken streams: 9 faults (4 / 5 / 0)

Streams that are a string of separate puddles, stop dead, start from nothing or run uphill.

- **Cause:** `tools/gen_world.py` lays narrow water diagonally: 57 water tiles meet the next only at a corner. The Salt climbs from 16.7 to 18.2 m between y 74 and 83, then drops to 15.8 (the Geographer's script does not check this).
- **Cheapest fix (small to a card):** In `gen_world.py`: a second tile wherever water would meet only at a corner; the bed's height never rising downstream; a spring or a pool at each source.
- **Fixed 2026-12-23, T172:** every stream's tiles meet along an edge, each river runs from a pool to the sea and its bed only falls, the Millburn meets the Salt, each creek ends in a pool or the river; `geo_check.py` `stream` and `uphill` keep it so. Where a river drops off a step the water is one stretched sheet: **fixed 2026-12-23, T192** (rendered falls and rapids, pools as wide as the flow needs). What stays: the wet band and the lip along its edge (T177).

- **184:209** (1) The marsh creeks are strings of separate puddles that touch only at a pin-point corner, so the water reads as beads on a string, one bead a tile or two long, not as a running creek. Also 181:212, 178:212, 184:207, 183:211 and 5 more. `A8-4`
- **38:56** (1) The stream leaving the tarn is a string of separate one-tile puddles touching only at their points, like beads on a thread, not running water. Also 39:57, 40:58, 41:59. Same: 42:60. `A1-11`
- **137:14** (1) The river begins from nothing: a square-ended strip of water with an M-shaped top laid on the dirt slope, with no spring, fall or rocks to feed it. `A1-19`
- **158:128** (2) The side stream stops a step short of the river it should run into: a thin strip of mud cuts it off, leaving a square pond between the river and the planks. Also 159:127. `A7-13`
- **204:233** (2) The creek that heads for the beach stops dead in a rounded end at the sand, with a scrap of sea foam and wet sand stuck on its tip; other creeks end just as bluntly in the mud, and one is a lone one-tile puddle (194,241). Also 205:233, 187:204, 188:213, 194:241 and 1 more. `A8-7`
- **196:107** (2) Beside the long boardwalk the stream breaks up into a row of separate pointed puddles, each about a tile across and touching only at the tips. Also 199:105, 201:104, 195:108. `A7-6`
- **150:78** (2) The river squeezes from a wide stream to a thin ribbon as the water climbs over a hump (locate.py gives 16.8 m upstream and 18.2 m here), so it seems to run uphill; it happens again lower down. Also 150:76, 150:79, 148:95, 147:92. `A5-8`
- **246:13** (2) The stream runs square into the face of a cube wall and vanishes, then shows again as a small dead-end scrap of water behind the wall: no spring, cave or gully. Also 247:11. `A6-19`

## 10. Trees on discs: 8 faults (2 / 5 / 1)

The big dark trees stand on a pale flat disc, like a model on its base.

- **Cause:** Two of the four tree pictures (`prop_tree_1`, `prop_tree_2`, Poly Haven's island trees) carry a slab of scanned ground at the foot.
- **Cheapest fix (small art card):** Re-render the two with the slab cut away and grass or roots over the join.
- **Already on a card or list:** nothing.
- **Fixed 2026-12-28, T187:** both trees stand in the ground, sunk to the top of their scanned plate and that hidden, roots of their own bark and
  grass over the join (24:159, 87:198, 169:133, 61:128 and their like); the two spruces of 28:38 are stood deeper, their hanging boughs in the ground.

- **24:159** (1) The dark trees end in a pale grey cut-off plinth with a black gap under its rim, so each looks set down on the grass like a model instead of rooted in it. Also 30:164, 52:137, 47:139, 19:179 and 21 more. Same: 111:143. `A3-9`
- **87:198** (2) The old gnarled trees stand on a pale flat slab with a hard dark rim, like a cut-out base laid on the grass, with no roots going into the ground. Also 82:192, 87:178, 98:189, 78:193 and 11 more. Same: 232:186. `A4-14`
- **169:133** (2) The big dark trees stand on a smooth pale slab with a hard dark rim, far brighter than the grass, so they look set down on a plate rather than rooted. Also 195:111, 190:114, 159:150, 178:164. Same: 219:77. `A7-15`
- **61:128** (2) The big tree's trunk ends in a pale, smooth-edged disc of its own ground that matches nothing round it, so it looks stood on the grass, not rooted in it. Also 57:136. `A2-16`
- **28:38** (3) The spruces have no trunk meeting the ground: the lowest boughs hang in two tails below where the trunk stops, so the trees seem to dangle. Also 23:39, 58:27, 64:1. `A1-28`

## 11. Shadows: 18 faults (0 / 12 / 6)

Shadows in hard flat steps, in whole tile diamonds, cut off in straight lines or lying where nothing casts them.

- **Cause:** Several causes. Block shadows are laid from the tile's own height, not where the block is drawn (`world.gd` `build_block_shadows`), and shadows are drawn for flat ground, then laid on slopes. The rest is not traced.
- **Cheapest fix (a card):** Most of the block shadows go when the rock kit replaces the blocks. Trace the rest first.
- **Already on a card or list:** world.md notes that rendered shadows fall on flat ground.
- **Partly fixed 2026-12-28, T187:** "hard flat steps, like a contour map" was one fault for every shadow in the game: an opaque window's buffer keeps 2 bits of
  alpha in this renderer, so a CanvasGroup's soft shadows came out in four steps. The window is see-through now (`main.gd` `_ready`) and holds 8
  (158:137, 204:168, 156:238's two-tone shapes, 199:114's disc). Left for T188: shadows cut off along straight lines and ones with nothing there to cast them.
- **Traced and fixed 2026-12-29, T188** (each shot with the shadow layer alone first):
  - no shadow at all: 70:208, 33:230, 13:228 are the slope's own light turning along the grid (it wanders now, `elevation.gd` `stray`); 156:238 and
    163:245 `shore_steep`'s ruled rectangles of deep water (they fade out, and a shore outside keeps its foam);
  - cut at the picture's edge: 230:187 (`crag_f`), and nine more pictures with a cut rim, faded (`render_props3d.py` `fade_rim`);
  - laid off the land: every shadow lies on the plane that fits its ground best (trees over 25 px off: 22 to 13 of 208); 21:226 and 23:232 have their
    rock standing there now;
  - true: 104:223, 146:216 (103:222 beside it) are the houses' roofs, a gable's upright edge, 116:193 a wall's and trees'. They stay;
  - gone before: 158:137, 204:168, 192:96, 4:247, 199:114, 127:245, 236:247 with T187, the blocks' (234:13, 146:6, 41:123, 2:225, 209:53) with the blocks;
  - 125:51: no bright pools seen today, cause not found. Not shot: 165:251, 34:231.

- **104:223** (2) The grass turns darker along dead straight level or upright lines on the screen, as if a shadow had been cut off with a ruler. Also 103:222, 116:193, 146:216. Same: 230:187. `A4-16`
- **156:238** (2) Shadows on the water end in a straight upright cut and stair-stepped edges, and boats, rocks and the lighthouse all lie in flat two-tone shapes with a hard outline. Also 163:245, 165:251, 170:259, 127:245 and 1 more. Same: 236:247. `A4-17`
- **70:208** (2) The meadow drops from bright to half as bright along a near-vertical line with nothing there to cast a shade; smaller dark smears stain the coast fields. Also 72:209, 33:230, 34:231, 13:228. `A3-15`
- **158:137** (2) Tree shadows on the river and on the red earth break into hard-edged flat patches, like a contour map, with small square steps on the water. Also 159:136, 153:123, 115:129, 135:89. `A5-12`
- **204:168** (2) Some shade falls in flat patches with hard contour-like edges in two or three steps, like a paint-by-numbers stain, while the cloud shade next to it is soft. Also 247:184, 161:146, 196:106, 154:125. Same: 192:96. `A7-17`
- **234:13** (2) The cube walls' shadows are stacks of whole-tile diamonds, darker where two overlap, with saw-tooth edges; they lie the same way across the waterfall. Also 233:17, 226:7, 208:1, 213:2 and 2 more. `A6-26`
- **146:6** (2) The blocks throw hard-edged blue-black shadows in exact tile diamonds, which overlap in darker squares where they cross. Also 134:10, 128:9, 38:6, 88:5 and 2 more. Same: 41:123. `A1-25`
- **2:225** (2) The wall's shadows fall as separate hard-edged tile diamonds with bright gaps between them. Also 2:224, 1:223, 2:227, 2:237 and 2 more. `A3-11`
- **4:247** (2) Big flat discs of darker water with crisp, stair-stepped rims surround the shore rocks, cutting across the sea's own shading. Also 12:247, 15:241, 29:247, 66:246 and 1 more. `A3-21`
- **199:114** (3) The green heath bushes have a round, hard-edged shadow disc under them as well as their slanting sun shadow. Also 219:172, 222:173. `A7-19`
- **125:51** (3) In the moor's dark stretches each grave post stands in its own round pool of bright ground, as if lit by a lamp, though it is noon and the post carries no light. Also 128:57, 120:40, 118:51, 108:51. `A2-15`
- **209:53** (3) Navy-blue tile-shaped patches of shadow lie on the scarp's top edge with straight sides and nothing there to cast them. Also 200:63, 203:59, 200:62. `A6-25`
- **21:226** (3) Blurred dark smudges, all the same two-lobed shape, lie on the grass with no plant or stone above them. Also 24:228, 34:226. `A3-25`
- **23:232** (3) Shadows of rocks and trees are sliced off in straight vertical edges, and turn darker still where two overlap. Also 23:182, 24:182, 62:189, 63:189 and 3 more. `A3-16`

## 12. Repeated litter: 12 faults (0 / 12 / 0)

The same stick with a stone, the same red pebbles and the same tufts, all at one angle, twenty to a screen.

- **Cause:** Few pictures a ground, spread evenly, never turned: their shadows are baked in.
- **Cheapest fix (small, then an art card):** Lower the share and clump it (`data/maps.gd` `decals`), then a few more variants rendered at other angles. Twigs only near trees.
- **Already on a card or list:** nothing.
- **Fixed 2026-12-28, T187:** fewer, clumped, bare ground between, each its own size; two or three more pictures of the branches, stones, pebbles and
  tufts at other angles; branches and sticks only within five tiles of a tree; the leaf models' cut-outs fetched, the red stones greyed, the dark
  dots of fine grass lifted to tussocks. What stays: the burnt ground's and the marsh mud's own texture repeat (166:46, 198:51, 211:210; no litter), and
  litter drawn over a gorse bush (203:163: rarer, not gone).

- **136:171** (2) The same few twigs, red bulbs and sprigs, always turned the same way, are sprinkled evenly over meadow and town square alike with no reason for being there. Also 132:173, 138:171, 142:173, 121:235 and 4 more. Same: 185:185. `A4-36`
- **211:210** (2) The marsh mud repeats: the same pale clod and dark nick come back once a tile in straight rows, most plainly where nothing grows; the same little trio of shells is dotted over it too. Also 201:207, 192:217, 196:241, 211:230. `A8-21`
- **203:163** (2) Twigs, pebbles and weeds that should lie on the ground are drawn over the top of the gorse, so they hang in the middle of the bushes. Also 177:129, 181:127, 224:143, 227:137 and 4 more. `A7-14`
- **223:142** (2) The heath repeats four pieces hundreds of times, all facing the same way: the same gorse bush, the same forked twig, the same stick-and-stone, and the same star-shaped weed. Also 177:129, 200:137, 219:120, 245:127 and 3 more. Same: 239:102. `A7-8`
- **166:46** (2) The burnt ground above the east bank shows its texture repeating about once a tile, in even diagonal ripples right across the screen. Also 169:44, 160:48, 175:44. `A5-16`
- **198:51** (2) The burnt ground is ruled with parallel light and dark diagonal bands at one even spacing right across the screen, so the texture's repeat is plain to see. Also 200:51, 206:44, 216:34, 208:54. `A6-27`
- **9:50** (2) The moor is littered with the same stick with a stone at its end, the same red pebbles and the same rows of three dark tufts, all at one angle and often in lines. Also 10:50, 7:93, 98:30, 97:27 and 1 more. Same: 11:92. `A1-27`
- **31:196** (2) The same forked piece of deadwood, lying the same way round, is strewn a dozen or more to a screen across open meadow with no tree near it. Also 28:196, 36:192, 29:194, 72:205 and 7 more. Same: 122:79. `A3-19`

## 13. Copied mounds and posts: 11 faults (0 / 8 / 3)

Every barrow, stone ring, boulder and grave post is the same picture the same way round.

- **Cause:** One picture each for the barrow and the stone ring; two or three for the posts.
- **Cheapest fix (an art card):** Two more barrows and rings, rendered turned. Fewer posts, set in rows or by barrows. The turf on the mounds matched to the moor.
- **Already on a card or list:** nothing.
- **Fixed 2026-12-28, T187:** three barrows (a doorway, a slipped lintel, one dug into) and two stone rings, no near neighbours alike (`World.LOOKS`), the turf
  the moor's own and running out into it, the rings' stone aged; the ring half in the pool (213:218) stands on dry mud; 83 posts became 37, two or three
  together by a barrow. What stays: the burnt wood's posts (216:34), the rockfall's boulders (129:2) and the wood's four trees, never turned (16:169). Found, not this card's: a rock
  piece's straight side drawn over a spruce (46:37, 6 tiles east; the same on `main`).

- **213:218** (2) One stone ring is laid half over the edge of the pool: two of its stones stand in the water with no ripple or wet foot while the others are on dry mud. `A8-14`
- **118:40** (2) Every turf mound is the same picture: same doorway, same lean of the slab, same four stones, always facing the same way; two often share one screen. Also 17:60, 29:61, 17:23, 18:42 and 10 more. Same: 40:80. `A1-16`
- **86:34** (2) The turf mounds sit on the moor like a lid: their grass is brighter and streakier than the ground's and ends at a hard dark rim with no turf running up to it. Also 10:86, 11:114, 17:60, 29:61 and 1 more. Same: 37:113. `A1-17`
- **216:34** (2) The burnt wood is one bare grey post in three sizes set out on an even grid, about three tiles between neighbours: it reads as fence posts, not scorched trees. Also 210:36, 206:44, 191:48, 200:51. `A6-28`
- **129:2** (2) The rockfall is about ten boulders in two shapes, each shape always facing the same way and set one to a tile in two neat clumps, with no scree or broken rock round them. Also 128:1, 129:1, 133:2, 134:1 and 2 more. `A1-15`
- **16:169** (2) The whole wood is about four tree pictures, never turned or resized, so the same leaning trunk and same broken branch show several times a screen. Also 19:166, 19:179, 24:180, 52:137 and 3 more. `A3-22`
- **212:216** (3) The same stone ring stands four times within about thirty tiles: same seven stones, same heap in the middle, turned the same way. Also 184:214, 190:239, 208:234. `A8-15`
- **84:23** (3) Bare grey posts stand singly about the open moor in two or three repeated shapes, with no stump, fence or wood to explain them. Also 79:24, 84:18, 98:20, 9:55 and 7 more. Same: 87:93. `A1-33`

## 14. The coast: 17 faults (1 / 10 / 6)

Cliff pieces that end in a sawn edge or repeat, a wreck standing upright on the sand, the same marks across the sea.

- **Cause:** Not traced. The same few pieces come round again, and some stop where they should end.
- **Cheapest fix (an art card):** Cliff ends and one more face, sand banked against each hull, the sea's marks at a second scale.
- **Already on a card or list:** T163 (stopped, held for Gate 17).
- **Fixed in part 2026-12-23, T173:** the kit's new rock: 238:246, 238:244, 20:232, 30:243 and 241:240 are gone. What stays: 254:243 (the map lays a run there with no
  end piece) and 241:243 (three looks of a run now, but the square boulder still comes round): both are T174's laying. The rest is not rock.
- **Fixed 2026-12-24, T163b:** the cliffs re-laid on real drops: 238:246, 254:243, 20:232 and 30:243 (the ends come down with the land), 241:243 (no piece twice in ten
  tiles), 62:244 (the scraps gone), 231:243 (no heather in the foam); 202:214's weed had already gone. In part: 232:246 (one small pane of wet sand is left by the bow), 59:244 and 231:241, sand is heaped on both hulls'
  land side, which the camera sees only at bow and stern. What stays: the upright wrecks and their clean sea side (a leaning one is a new render, for a gate), 150:254 (the isle's
  back), 244:234, 241:240 and 247:244 (in the pieces' pictures), and the sawn outer edge of the shore pieces' shadow in the shallows (the Joiner, the Caulker; there before).

- **238:246** (1) The rock at the cliff's west end is a heap of tiny sharp triangles, like crumpled foil, butted against smooth soft-edged cliff, with a black hole left between the two. Also 237:243, 235:243, 238:244. Same: 155:264. `A8-11`
- **150:254** (2) Round the back of the isle a flat grey ribbon of shallows is cut hard against black deep water, with no foam and no slope between them. Also 150:256, 159:247, 161:249. `A4-19`
- **202:214** (2) Bundles of seaweed and scatters of shells lie crisp and dry on top of the deepest, darkest water in the middle of the pool and the river. Also 200:214, 202:213, 172:213, 174:213 and 2 more. `A8-20`
- **231:241** (2) The wreck sits dead level and upright on its keel at the tideline, hull whole, both masts and rigging up, with no lean, no sand heaped against it and no broken timber: a ship set down on the beach, not driven into it. Also 228:246, 220:244. `A8-13`
- **241:243** (2) The same cliff piece comes round again every ten tiles: the same square boulder, the same dark ledge and the same crack beside it. Also 251:243, 240:244, 249:243. `A8-10`
- **238:244** (2) The cliff is made of upright panels with a straight vertical line where each meets the next; the pieces don't share rock or shadow across the line. Also 240:244, 250:243. `A8-9`
- **232:246** (2) The wet sand and foam at the tideline is broken into angular shards with ruler-straight hairline edges, as if panes of glass overlapped. Also 210:242, 212:242, 216:242, 190:246. `A8-18`
- **254:243** (2) The last cliff piece ends in a clean vertical cut and the grass beside it runs flat down to the water with no bank, so the cliff looks like a screen stood in front of a lawn. Also 255:244. `A8-8`
- **20:232** (2) The sea cliff stops at full height in a cut end against open grass, and the field runs on beside it to the water with no slope to explain the drop. Also 40:235. `A3-13`
- **30:243** (2) The boulder at the cliff's end is cut off in a dead straight vertical line where it meets the smooth cliff face, is covered in sharp gravel-like chips unlike any rock beside it, and the same boulder is used at (4,245) and (68,243). Also 4:245, 68:243, 14:238. `A3-12`
- **59:244** (3) The wrecked Grey Margaret stands bolt upright on the tideline with a clean lower edge: no sand is banked against her hull and she is not sunk into the beach. Also 63:241, 57:245. `A3-23`
- **62:244** (3) Two scraps of shore about one tile each, with the same tuft of weed on both, sit in the water off the wreck's bow like leftover tiles. Also 63:243. `A3-24`
- **244:234** (3) The big crag on the slope has a ruler-straight upright edge down its front and a flat cut-off base sitting on the grass, with no scree or tuft around it. `A8-33`
- **241:240** (3) The turf lip on the cliff is bright yellow-green and lies like a rope along the edge, against darker, bluer grass behind it. Also 247:240. `A8-28`
- **231:243** (3) Pink heather and green ferns grow out of the wet sand inside the foam line by the wreck's bow. Also 232:243, 232:245. `A8-30`
- **247:244** (3) Smooth, shiny olive pebbles, all the same egg shape, are strung along the cliff foot and look like glass beads beside the rough rock. Also 239:245, 243:245, 244:245, 248:245. `A8-32`

## 15. Black heather: 6 faults (2 / 4 / 0)

The heaths are dotted with pure black bushes, often a dozen or more to a screen.

- **Cause:** One picture. `decal_heather_0.png` is nearly black (mean brightness 22; the other two heathers are 63 and 72). The gorse bushes themselves are fine.
- **Cheapest fix (small):** Re-render that one picture lighter (`render_props3d.py` `heather`), then re-bake. Tried without it: the black goes, but the heath then looks bare, so replace it rather than drop it.
- **Already on a card or list:** nothing.
- **Fixed 2026-12-22** (the small fixes). The cause was not the light: Poly Haven ships that bush's leaf cut-out as a map of its own, the renderer never fetched it, and each leaf card's black ground showed (`render_props3d.py` `CUTOUT`).

- **222:146** (1) Every gorse bush is a flat, almost pure black cut-out with no leaf, stem or sunlit side, while the green bushes, trees and man beside it are lit normally, so the heath looks covered in ink blots. Also 177:129, 190:119, 200:139, 223:125 and 4 more. Same: 243:106. `A7-7`
- **229:179** (2) The heath bushes are nearly solid black cut-outs with no lit side, next to grey-green shrubs in full sun. Also 231:181, 234:175, 243:179, 207:172 and 4 more. `A8-25`
- **162:32** (2) The heath's bushes are almost pure black shapes with no sunlit side, beside plants and stones that are lit normally. Also 160:36, 154:37, 148:47, 151:51 and 2 more. Same: 86:244. `A5-17`
- **155:22** (2) The heath's shrubs are almost solid black silhouettes with no light on their leaves, while the sticks, stones and flowers beside them are lit. Also 155:26, 157:25, 167:1, 157:5. `A1-26`

## 16. The Warrens' mouth: 5 faults (0 / 2 / 3)

The Warrens' mouth is a thin wall with open heath level behind it.

- **Cause:** Not traced. From the play camera there is no hill behind the crest, and three kinds of rock meet there.
- **Cheapest fix (a card):** Raise or fill the ground behind the crest, and carry its rock on to the scarp.
- **Fixed in part 2026-12-23, T172:** the Ember scarp's two tiers now rise straight behind the crest, so the cave leads into a hill. What stays: the scarp is cubes until T174, and the rock's mismatch, the shard over the mouth and the speckled floor (T174, T191).

- **177:86** (2) The Warrens' mouth is a hole in a thin free-standing wall: level open heath carries on directly behind its mossy crest at the same height as in front, so the cave leads into nothing. Also 169:82, 171:83, 175:81, 179:81. `A6-10`
- **175:81** (2) A ragged pure-black shard sticks out behind the crest over the cave mouth and lies across the lit heath, looking like the back of the cave poking through. `A6-22`
- **187:87** (3) The Warrens' rocks don't match each other or the land: noisy black-and-white speckled boulders, smooth pale wall and glossy dark blocks are stuck together with hard edges, near white in a rust-and-soot country. Also 162:86, 169:82, 176:86, 186:77. `A6-21`
- **176:86** (3) The floor of the cave mouth is a flat grey sheet that breaks into dotted specks where it meets the gravel outside. `A6-35`
- **187:84** (3) East of the big boulder the Warrens' rock ends in a straight-cut slab of brown earth raised off the ground, with solid black under its edge. `A6-23`

## 17. The mill: 5 faults (1 / 2 / 2)

The mill stands well, but its water does not: the fall is a flat hanging sheet, the weir a strip of paving, the launder starts in the air.

- **Cause:** The fall looks to be the water's own mesh stretched down the cliff (`build_water` lifts each corner to the land). The rest is not traced.
- **Cheapest fix (an art card):** A rendered fall and weir, and the launder joined to the race.
- **Already on a card or list:** no: Later's "The mill after T116" is its wheel and its sounds.

- **Fixed 2026-12-25, T180** (the fall itself by T192): the stream has its 1 m step, a weir of set stones with a clear sheet over it; the launder takes the stream above the fall and
  runs on trestles to an overshot wheel that turns; wood and stone read in the shade, a lantern by the wheel; the crates stand on the yard.
- **232:41** (1) The Millburn's waterfall is a stretched flat green sheet hanging in the air: a black pointed hole is torn out of its middle, its left side is cut dead straight from top to bottom, and there is no foam, lip or rock behind it. Also 231:40, 230:40. `A6-1`
- **227:53** (2) The mill's wheel, launder and whole east side are almost solid black, while the wall next to them is fully lit, so the wheel reads as a cut-out with no wood or depth; the stack of palings by the door is the same black. Also 222:55. `A6-17`
- **232:47** (2) The weir is a flat strip of paving laid on the water: the stream stands at the same level on both sides, the spill is a white patch with a grey cut-out in it, and its right-hand end is a pure black slab. Also 230:47, 235:47. `A6-15`
- **226:55** (3) The mill's stacked crates stand in the race: the water's edge passes in front of them and they rest on the water's surface with no wharf or bank under them. `A6-14`
- **226:45** (3) The launder that should feed the wheel starts from nothing: its top end stops in the air against a rock cube, dry, with bare gravel between it and the stream, and the race begins as a round-ended pool under it. Also 226:47. `A6-16`

## 18. Empty ground: 5 faults (0 / 3 / 2)

Whole screens with nothing to look at: the south-east heath above all.

- **Cause:** The land's scatter is even and there is no landmark there.
- **Cheapest fix (a card):** A track, a few outcrops and one landmark on the south-east heath, by hand.
- **Already on a card or list:** nothing.
- **Fixed 2026-12-29, T190** (`tools/waymarks.py`; `tools/mockups/t190_seams_1.jpg`, `_2.jpg`): a drovers' track over the heath from the marsh road to the log bridge, past a ruined fold and
  a barrow on a low rise; a field path through the gate of a wild hedge to a stand of oaks; a broken hedge and oaks behind the cove; a fall of rock across the pass's
  band. The crags at 241:105, 200:137 and 245:127 are T174's: this card only gave them fallen stone. What stays: open ground between, on purpose, and every tree, bush and stone on its tile's centre (552, was 514).

- **242:206** (2) The green slope behind the cove is a great bare lawn: across three screens there is one oak, one other tree and a few crags, and otherwise only the same ground litter. Also 238:210, 244:230, 234:206. `A8-27`
- **219:120** (2) Screen after screen of the heath has only the same small litter scattered evenly: no track, rock, rise or landmark to walk towards or tell one part from another. Also 200:137, 223:142, 228:165, 245:127. Same: 241:105. `A7-10`
- **131:158** (3) A whole screen of meadow west of the river holds nothing but grass and litter: no tree, rock, path or rise in the ground. Also 131:140, 124:79. `A5-19`
- **138:5** (3) Pebbles, flowers and black shrubs are squeezed into one straight strip along the pass's lip, as if swept into a line. Also 141:2, 137:5. `A1-32`

## Thrown out

- 129:17, wrong: Round the corner of the Hollow Deep's crag the rock turns into a flat, nearly black panel with smeared upright. This is the crag's side turned away from the sun; at play zoom it reads as a real shadow with slabs and ivy in it. `A1-31`
- 68:36, wrong: The standing stones do not look like one ring. It reads as a ring of standing stones: all of one brown rock, uneven in size as such rings are (two of the tall ones are the same picture, though). `A2-19`
- 92:242, wrong: The rampart's west wall ends at the beach in a bare slab like a card on its edge, with no end post. Enlarged, the wall does end in a squared upright with a lit face, which reads as an end post. `A4-38`
- 157:165, wrong: The road to the bridge has the same short pale upright streaks every tile or so, and flowers and sticks in the. It reads as rough dirt: the pale streaks are faint and measure no more regular than plain grass, and missing ruts are taste. `A5-22`
- 105:160, wrong: The road in the west meadow is pinched and holed with grass beside a tree until it nearly breaks in two. The road narrows between two trees but stays unbroken, as a worn track would. `A5-23`
- 221:55, wrong: The millstone in the yard stands bolt upright on its edge, leaning on nothing, softer and blurrier than the ca. It reads as a spare millstone propped by the mill door against the palings, which is what it is meant to be. `A6-34`
- 1:113, no player can see it: A thin dotted line of pale pixels runs along the foot of the walls and blocks where they meet the ground. The dots are there but one dim pixel each; I only found them by enlarging the shot three times. `A1-34`
- 77:251, no player can see it: The same pale cloud marks repeat across the open sea in a regular grid. From the nearest beach tile only a dark corner of deep sea shows; its marks are barely visible and no grid can be made out. `A3-26`
- 145:265, no player can see it: The same pale smudges repeat across the deep sea in an even grid. The smudges do repeat every eight tiles when measured, but they are so faint on dark water that no grid can be seen. `A4-34`
- 200:257, no player can see it: The pale smudges on deep sea repeat in an exact grid every eight tiles. The spot is 11 tiles out; from the nearest beach the smudges are too faint for any repeat to show. `A8-34`
