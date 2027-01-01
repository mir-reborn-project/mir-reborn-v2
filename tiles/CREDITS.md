# Art sources

Photo textures are from [Poly Haven](https://polyhaven.com), released under
[CC0](https://polyhaven.com/license) (public domain; credit not required, but
given here with thanks). They are downloaded and processed by
`tools/fetch_textures.py` and `tools/gen_props.py`:

forrest_ground_01, brown_mud_dry, cobblestone_floor_04, coast_sand_01,
farm_soil, weathered_planks, castle_wall_slates, grey_roof_tiles,
white_rough_plaster, weathered_brown_planks, wood_planks_dirt, rock_face_03,
aerial_grass_rock, monastery_stone_floor, rock_wall_07, stacked_stone_wall,
bark_brown_02.

Characters, monsters (`sprites/` except hero and fox) and item icons (`items/`) are rendered in
Blender (`pip install bpy`) from the CC0 [Universal Animation Library](https://opengameart.org/content/universal-animation-library)
mannequin and animations by [Quaternius](https://quaternius.com), by
`tools/render_chars.py` and `tools/render_items.py`. The heroes' swing (`tools/swing.py`, 2026-12-25) is made from a chop of the CC0
[Universal Animation Library 2](https://opengameart.org/content/universal-animation-library-2), also by Quaternius. The T41 test character (`sprites/testchar/`) is
the Monk of the CC0 [LowPoly RPG Characters](https://opengameart.org/content/lowpoly-rpg-characters)
by [Quaternius](https://quaternius.com), rendered with its own rig and Idle/Walk clips, colours muted. The T52 test characters (`sprites/testbase/`, `sprites/testbase2/`) are the Peasant and Ranger outfits of the CC0 [Modular Character Outfits - Fantasy](https://quaternius.itch.io/modular-character-outfits-fantasy) on the Regular male, with the head, hands and hair of the CC0 [Universal Base Characters](https://quaternius.itch.io/universal-base-characters), both by Quaternius, moved by the mannequin's clips. The inn's pianist (`sprites/pianist/`) is the same Peasant outfit (its other colour set) on the Regular male with the Long hair and Beard of Universal Base Characters, seated by the mannequin's Sitting_Idle_Loop clip with his hands placed on the keys in code; his bench and the upright piano (`prop_piano1x2_0.png`) are modelled in code (`render_chars.py`, `render_props3d.py` `build_piano`). The tavern's regulars and Marta (`sprites/drinker_*/`, `sprites/barkeep/`) are the Peasant and Ranger outfits, male and female, on the Regular bodies with the heads, hands and (tinted) hair of Universal Base Characters, seated or standing by the mannequin's clips; their stools and tankards, the bar's tankards and bottles (`prop_bar*`) and the inglenook (`prop_hearth1x3_0.png`) are modelled in code. Buildings
(`tiles/saltmere/bld_*.png`) are modelled and rendered by
`tools/render_buildings.py` using the Poly Haven textures above. The plaza's four houses (T81) also use the Poly Haven CC0 textures thatch_roof_angled, reed_roof_04, clay_plaster, rough_plaster_broken, old_stone_wall_02 and mossy_stone_wall; the woven wattle seen through fallen daub is drawn in code.

Props, trees and ground cover rendered by `tools/render_props3d.py` come from
CC0 Poly Haven 3D models: wine_barrel_01, wooden_bucket_01, wooden_bucket_02,
wooden_crate_01, wooden_crate_02, wicker_basket_01, wicker_basket_02,
ceramic_pot, planter_pot_clay, brass_pot_01, brass_pot_02, brass_vase_01,
brass_vase_02, brass_candleholders, brass_goblets, wooden_bowl_01,
wooden_cutting_board, wooden_lantern_01, vintage_oil_lamp, treasure_chest,
wine_bottles_01, food_apple_01, food_lime_01, food_pomegranate_01, lemon,
yellow_onion, sweet_potato, hamburger_buns, croissant, tree_stump_01,
tree_stump_02, rock_moss_set_01, rock_moss_set_02, tree_small_02,
island_tree_01, island_tree_02, fir_sapling_medium, pine_sapling_medium,
searsia_lucida, fern_02, grass_medium_01, grass_medium_02, dandelion_01,
celandine_01, periwinkle_plant, weed_plant_02, nettle_plant, stone_01,
dry_branches_medium_01, bark_debris_01. The market stalls, well and lampposts
are built in code by the same script (timber: weathered_brown_planks; roof:
grey_roof_tiles; striped canvas generated).

The Tarred Gull's furniture (`prop_table1x2`, `prop_bench1x2`, `prop_bed2x1`, `prop_shelf`) is
rendered from Poly Haven CC0 models: dining_table, painted_wooden_bench, vintage_day_bed,
wooden_bookshelf_worn.

The T24 furnishing kit (`prop_stool`, `prop_chair`, `prop_chest`, `prop_wallshelf`) is rendered
from Poly Haven CC0 models: wooden_stool_01, painted_wooden_chair_01, treasure_chest,
painted_wooden_cabinet, jug_01. The hearth, counters (`prop_hearth1x2`, `prop_counter2x1`,
`prop_counter1x2`), keg rack and rug (`decal_rug`) are built in code in
`tools/render_props3d.py` from the weathered_brown_planks photo texture and the project's own
stone texture; the rug cloth is generated.

The wood's animals (T57, `tools/render_chars.py` `animal` stage; sprites in `sprites/stag`, `hind`, `boar`,
`hare`, `rook`), all CC0 from OpenGameArt.org: "Old Deer Male" (`deer1.blend`), "Deer Female" (`doe.blend`)
and "Rabbit" (`rabbit.blend`) by CDmir; "Boar" (`boar_0.blend`) and "Raven" (`raven_0.blend`) by Teh_Bucket.
Re-textured in code from their packed images; the raven is tinted to a rook's blue-black.

The dungeons' own monsters (T138, the same stage; sprites in `sprites/rat`, `squirrel`, `limule`, `mudeater`), all
CC0 from OpenGameArt.org by CDmir (Čestmír Dammer, www.kelgar.org): "Evil Giant Rat" (`rat_2.blend`), "Undead
Squirrel" (`undeadsquirrell.zip`), "Swamp Limule" (`limule-final.blend`) and "Mudeater" (`mudeater.blend`).
Re-textured in code from their own images and graded (muted, rotted, silted); the limule's and the mudeater's
deaths are made in code (a roll, a fall). In the game they are the Ash and Cinder Gnawer, the Marrow Chitter, the
Brine Crawler and the Silt Grubber. Their rare versions (`sprites/rat_rare`, `squirrel_rare`, `limule_rare`,
`mudeater_rare`) are the same models with spurs and crusts made in code.
The stall awnings' canvas (T106) is Poly Haven's CC0 `hessian_380`, dyed in code.

Everything else in `tiles/` and `items/` is generated by the scripts in
`tools/` and is original to this project.

Rebuild order: `python3 tools/gen_world.py && python3 tools/gen_tiles.py && python3 tools/fetch_textures.py && python3 tools/gen_props.py`,
then the Blender renders: `python3 tools/render_chars.py`, `python3 tools/render_buildings.py`, `python3 tools/render_items.py`, `python3 tools/render_props3d.py`,
and finally `python3 tools/pack_sprites.py` (packs hero.zip, fox.zip and the renders into `sprites/`).

T184: the trade road's walkers (`sprites/pedlar/`, `sprites/carrier/`, `sprites/carrier_load/`) are the Peasant parts of the same CC0 Modular Character Outfits - Fantasy with the head, hands and hair of Universal Base Characters, dyed, the pack, straps and sack in Poly Haven's CC0 `brown_leather` and `hessian_230`; the sentry (`sprites/sentry/`) is its Ranger parts, his walk the CC0 Universal Animation Library's `Walk_Formal_Loop`.

T80: the skeleton (`sprites/skeleton/`, Restless Bones and Barrow Bones) is "Boneman" by sandsound on [OpenGameArt](https://opengameart.org/content/boneman) (CC0; its mesh is from ScoutingNinja's CC0 "Dungeon Pack"), rendered with its own idle, walk, attack and dying clips (`render_chars.py` `md5_*`). The Drowned (`sprites/drowned/`) is the Peasant parts of Quaternius's CC0 Modular Character Outfits - Fantasy on the Universal Base Characters head and hands, tinted green-grey, moved by the mannequin's clips (the UAL has no zombie clips).

T67 (the new lands): the grounds `heath`, `mud`, `scree`, `burnt` and `frostgrass` are CC0 Poly Haven photos (`sparse_grass`, `brown_mud_02`, `brown_mud_rocks_01`, `burned_ground_01`, `forrest_ground_01`), tinted and lit by `fetch_textures.py` `province()`. The dead and burnt trees (`dead_quiver_trunk`), heather (`shrub_sorrel_01`, `wild_rooibos_bush`), reeds, twigs and frost decals (grass, `dry_branches_medium_01`, `bark_debris_01`, `stone_01`) are CC0 Poly Haven models rendered by `render_props3d.py`; the barrow mound, seal shrine, cairn, standing stones and ruined watchtower are built in code with CC0 Poly Haven rock photos (`rock_wall_08`, `marble_rock_02`, `castle_wall_slates`).

T93b/T93d (the rock kit, `tools/render_rocks.py`): the cliff faces use the CC0 Poly Haven photo `dark_rock_02` (with its displacement and normals) and, since T93d, the CC0 Poly Haven photoscanned rocks `boulder_01`, `rock_07` and `coast_rocks_05`, decimated, greyed and stacked along the faces; the grass edge is the map's own `grass.png`.

T134 (the dungeons' wall kit, `tools/render_rocks.py --dwall`, `tiles/warrens/rock_dwall_*`): the rock kit's CC0 Poly Haven photo `dark_rock_02` and photoscanned rocks `boulder_01` and `rock_07`, graded to each dungeon's stone; the arches' voussoirs and the stairs' treads are modelled in code and wear the same CC0 rock photo.

T136 (each dungeon floor its own look and its clutter): the floors are CC0 Poly Haven photos at their real size, lit and tinted by `fetch_textures.py --t136` (`FLOOR_PHOTOS`): the Upper Runs `dirt`, the Deep Runs `dry_mud_field_001`, the Cinder Galleries `rocks_ground_06`, the Barrow Passage `forest_ground_05`, the Ossuary `gravelly_sand`, the Drowned Crypts `stone_tiles_02`, the Sunken Nave and the Hollow Deep's chamber `slab_tiles`. The clutter (`render_props3d.py`: roots, rubble, fallen stone and arches, ember seams, nests, grave slabs, burial urns, broken biers, weed, salt crust) is modelled in code and wears the CC0 Poly Haven photos `bark_brown_02`, `forrest_ground_01`, `rock_wall_08`, `clay_plaster` and `weathered_brown_planks` and the photoscanned rocks `boulder_01` and `rock_07`.

T144 (the Hollow Deep's set pieces, `tools/render_rocks.py --t144`, `tiles/hollow/rock_dwall_hollow_{lintel,slabs,niche,column,colfall,pews}_*`, the lips, the coffins and the salt crust): the wall kit's CC0 Poly Haven photo `dark_rock_02` and photoscanned rocks `boulder_01` and `rock_07`; the lintel, slabs, niches, columns and pews are modelled in code; the pews and the coffins wear the CC0 Poly Haven photo `weathered_brown_planks`; the bones (here and since T107's heaps) the CC0 Poly Haven photo `lambis_shell`.

T116 (the mill, `tiles/saltmere/bld_kit_mill.png`, its weir `rock_weir_0` and the millstone `prop_millstone_0`): the mill is modelled in code (`render_buildings.py` `village_mill`, `mill_house.py`); its boards and shingles (T194, `tools/mill_house.py`) wear the CC0 Poly Haven photo `brown_planks_03` (Rob Tuytel), its ground storey and the millstone `castle_wall_slates` (Rob Tuytel), its timber `weathered_brown_planks`; the weir is modelled in code in the quay's CC0 Poly Haven `granite_tile`.

T193 (an investigation, nothing in the game): one of the four jogs in `tools/mockups/t193_film.mp4` is a real man's, put on our own figure by `tools/motion.py`. The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

T207 (the drowned in the salt chapel's pews, on `tiles/saltmere/rocksheet_chapel.png`; `tools/pew_sitters.py`): seven people from Quaternius' CC0 Modular Character Outfits - Fantasy and Universal Base Characters, sat down with the CC0 Universal Animation Library's `Sitting_Idle_Loop` and posed by hand; their hood, kerchief, hat, shawl, smock, hair and weed are modelled in code, the cloth in the CC0 Poly Haven photo `hessian_230`.

The dungeons' glowing crystals (2026-12-31, `tiles/warrens/crystals.png`, `tiles/hollow/crystals.png`; `tools/render_crystals.py`): modelled in code; clouded by the CC0 Poly Haven photo `marble_rock_02`, grown from rock wearing the CC0 Poly Haven photo `rock_wall_08` and the CC0 Poly Haven scans `boulder_01` and `rock_07`.
T212 (the great salt crystal by the salt chapel's altar, on `tiles/saltmere/rocksheet_chapel.png` and `rock_laid_chapel.png`; `tools/chapel.py` `great_crystal`, by `tools/render_crystals.py`; the icons `items/tallow_candle.png`, `salt_glim.png`, `deep_glim.png`): modelled in code; clouded by the CC0 Poly Haven photo `marble_rock_02`, which is the candle's tallow too; its salt is the game's own `sand.png`.

T209 (Vael, the barrow queen, `sprites/vael/`; `tools/vael.py`): modelled, dressed and posed in code from the owner's own pictures. Her body, face and skin are from [MakeHuman](http://www.makehumancommunity.org/)'s CC0 assets (its base mesh, shapes, rig and skin images); the cloth, gold, bone and antler are clouded by CC0 Poly Haven photos (`tools/gear_kit.py` fetches them).
