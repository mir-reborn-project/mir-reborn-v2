---
paths:
  - "tools/render_*.py"
  - "tools/gen_tiles.py"
  - "tools/gen_props.py"
  - "tools/gen_ui.py"
  - "tools/gen_sounds.py"
  - "tools/fetch_textures.py"
  - "tools/polyhaven.py"
  - "tools/kaggle_render.py"
  - "tools/render_device.py"
  - "tools/style_*.py"
  - "tools/pack_sprites.py"
  - "data/props.gd"
---

# The art pipeline: scale, render scripts, Blender, Poly Haven, Kaggle

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## From CLAUDE.md's "Code map"

- Scale and grounding rule: **everything is real size** (1.83 m = 88 px) and
  comes with its **true shadow rendered in Blender**; nothing is enlarged "to
  read better" (that made props look like toys floating over guessed shadows).
  `data/props.gd` (generated) holds `SUN` (shadow direction) and `ANCHORS`: the
  pixel of each 3D-rendered sprite that sits on the tile centre, and for
  `shadow_*`/`bldshadow_*` sprites also the scale they are stored at. Sprites
  with an anchor are never mirrored or guessed at; since T104 every prop has one (a placeholder PNG with
  none falls back to `PROP_BASE`). T104's `@haystack` (2 variants), `@scarecrow` (both 1.5x) and `@ship`
  (1x, the two wrecks on the south shore, run aground and heeled) are built in code from CC0 photos
  (`tinted_mat`: tint, grey, noise-masked stains, wear bands by height; `loft`, `rope_line`, `spar`, `straws`). T104b: the ship's sand heap keeps only its wet rings (a holdout by the per-ring `fade` attribute, broken by noise), so the map's own sand shows round her; an object with `["model_only"]` is hidden in `render_passes`' shadow passes (held out, its shadow under it would show).

## Art pipeline (all scripts in tools/, ignored by Godot via tools/.gdignore)
Rebuild order:
1. `gen_world.py` → `data/world_saltmere.gd` (80×80 layout from shapes).
   Placements after existing ones keep earlier spawns stable. Since T92 the town is
   `tools/town.py`, a hand-written list (every building a kit piece at its top-left tile,
   stalls, lamps, props, boats, people, the rampart, each with what it is for; the quay
   straight across the screen at x + y 96-99, the basin below): `stamp()` lays it over
   today's map, `gen_world.py` checks every step is reachable and writes the map's `KIT`
   table. `python3 tools/town.py` prints it with a rough camera check; place, run
   `gen_world.py`, run `town_preview.gd`, look, adjust.
2. `gen_tiles.py` → procedural textures/decals (water, hedges, decals, glows).
   `gen_noise.py` → `tiles/noise.png` (tileable noise for `ground.gdshader`).
   `gen_tiles.py tide` writes only T96's tide line, `decal_wrack_0-3` and `decal_shingle_0-2`.
3. `fetch_textures.py` → CC0 Poly Haven photo textures over the placeholders.
4. `gen_props.py` → the cave mouth (hand-drawn; T107 replaces it).
5. Blender (`pip install bpy`): `render_chars.py` (people/monsters →
   `tools/.cache/chars_raw`), `render_buildings.py` (→ `tiles/saltmere/bld_<x0>_<y0>.png`,
   re-run after moving buildings), `render_items.py` (→ `items/`), `render_portraits.py` (→ `ui/hero/`; re-run a new armour's, helmet's or weapon's, by name),
   `render_props3d.py` (CC0 Poly Haven 3D models → `prop_*`, `shadow_*`,
   `decal_*` PNGs + `data/props.gd`: kegs, crates, goods, rocks, stumps, trees,
   pines, bushes, ground cover; `"@stall"`, `"@well"`, `"@lamppost"` are built
   in code. Each sprite is rendered three times: model, sun shadow, contact
   darkening. `--sheet out.png` writes a contact sheet for checking sizes.
   `"id:mesh_prefix"` picks one model out of a multi-variant file).
   `render_fx.py` (T117) → `fx/fx_<id>.png`, the abilities' effects as strips of frames: the game's camera, or
   top-down for what fx.gd lays flat, or level for the sigils; a light pass (emission on black, stored as alpha) and
   a solid pass (sun-lit, alpha); the owner's glyphs read from `tools/fx/` by parsing (`recorded`); `--only <ids>`,
   `--draft`, `--sheet out.png`. The Sellsword's 15 slots take ~1 min here at 32 samples; the Ashcaller's fire
   (volume noise, T118) is the slow part, see PLAN's table; the Saltbinder's 9 slots (T119, `SALTBINDER`) ~1 min.
   `render_buildings.py` uses the same sun and passes and also writes
   `bldshadow_*`. Trees take ~1.5 min each, all buildings ~12 min.
   The slice's houses (T81–T86): `PRESETS` `village_cottage`, `village_house`,
   `village_smithy` (and T85's `norse_cottage`, a mock-up only); `LOOKS` gives
   the four (no two alike); `SHARED` is T85's wear and parts (damp to 0.8 m,
   streaks, `cracks`, `moss`, door hood, lantern, shutters, sag, woodpile);
   `thatch_roof` is T86's cut edge, block ridge and spars, `roof_age` its moss
   on the lowest third; the walls are the `daub` texture (`village_textures`).
   Round them stand `render_props3d.py`'s `@woodpile`, `@handcart`, `@hurdle`
   and `@bench` (T87; Saltmere props `A U p t Y`).
   `gen_props.py` now only makes the cave mouth.
6. `pack_sprites.py` → `sprites/` + `data/sprites.gd` (fox.zip and
   renders: 8 directions, used anims only, cropped, ≤2048 px wide). Sets with
   no raw renders in `tools/.cache/chars_raw` keep their committed layout, so
   re-render only the characters you changed.
7. `gen_ui.py` → `ui/` (UI art in stone and gold, procedural ornaments;
   sizes match `tools/mockups/ui_preview.gd`). Fonts in `fonts/`
   (Marcellus SC, Spectral; OFL licences beside them).
   `render_icons.py` (T120, Blender) → `ui/icon_<id>.png`, the nine abilities' runes (owner: "rune art that shows pictorial representation of the ability"): each rune's strokes (`ICONS`) cut as a groove into a disc of dark stone (Poly Haven's `rock_face_03` photo and displacement) and inlaid with worn gold, one sun from the upper left, the groove's floor faintly lit in the class's colour; 224 px (2x the big ring's 111 px icon), ~5 s an icon at 64 samples; `--only <ids>`, `--sheet out.png` (each in the big and the small ring); `S(..., hollow=True)` cuts a stroke's inside deep and dark (the skull's sockets); the Drowned Captain's rune is `CAPTAIN_HAT` "patch" (an eyepatched skull over crossbones, the owner's pick at Gate 14; "tricorn" and "none" kept).

7. `gen_sounds.py` → `sounds/` beds, spot sounds and town effects (T40): CC0 OpenGameArt
   recordings made into seamless loops, plus bells, owls, the dungeon chant, the town's
   murmur and cave drips synthesised in code (numpy + scipy, ffmpeg). `python3
   tools/gen_sounds.py chant owl` rebuilds only those slots. Combat sounds (T39) were
   cut by hand and have no script.

Downloads cache in `tools/.cache/` (git-ignored). Credits: `tiles/CREDITS.md`,
`sounds/CREDITS.md`.

Rendering on a GPU (owner request, 2026-11-29): `tools/kaggle_render.py` runs one render command on
Kaggle's free GPU and pushes what changed to a new `kaggle-render-<date>-<time>` branch (its docstring
holds the owner's one-time setup and the cell they paste; check that branch, then open its pull request).
`RENDER_GPU=1` makes the render scripts use every GPU Blender finds (`tools/render_device.py`: OptiX, then
CUDA), the CPU otherwise. A rock variant is 95-97% Cycles time (`run_x4` 38 s, `tall_run_x4` 79 s on the
cloud's 4 cores, 2026-11-28), so a GPU should make it about 3-8x faster. Tested 2026-12-01: `boulder_a` on
Kaggle's T4 by OptiX in 4 minutes with the setup (bpy, the clone, the rock library), the same as the CPU's
render (0.06/255 apart, the same anchors), so a run's fixed cost is a few minutes: give Kaggle whole sets.
Where a render runs is a rule in "A draft first" in `plan/art.md`: drafts here; a full set estimated over 20 minutes
here goes to Kaggle (its table holds one render's time here, by kind; each re-render card a "Full set" line).
Character sets are the exception (T114): the 30 hero sets took 709 min on Kaggle's T4s by OptiX, ~3x this cloud's
CPU (~10 min a set), since a 128 px frame is mostly Blender's per-frame work, not Cycles: render characters here.

## From CLAUDE.md's "Hard-won gotchas"

- Blender: colours are linear — convert sRGB with `c ** 2.2`; glTF rigs import
  with quaternions (set `rotation_mode = "XYZ"` before using Euler); clear
  objects, not the factory settings, between renders or materials vanish.

- Poly Haven ships a leaf's cut-out as a map of its own (the API's `Alpha`): the 1k glTF's photo is a JPEG with none, so a
  leaf card renders whole, its black ground showing. `render_props3d.py` `CUTOUT` lists the models whose cut-out is fetched
  and linked (`wild_rooibos_bush`: the heather was black, 2026-12-22; T187: every leaf model the ground cover, bushes and trees use, 17 of
  them, each with its map's name in the API). A new leaf model: add it. `CALM` multiplies a scan louder than any stone here (`stone_01` was the
  "red pebbles"), and lifts `grass_medium_01`: its blades are finer than a pixel, so a clump was one dark blot.
- T187, `render_props3d.py`: `--work <dir>` renders kinds or one variant (`barrow2x2:1`) to `<dir>` without touching the game, so several run side by
  side (`PROPS_THREADS=1` each); `--file <dir>` then writes `tiles/` and `data/props.gd` once. `P(..., sink=m)` stands a scan m deep and `bury`
  hides all of it under the ground (the island trees' plate of scanned earth); `@treefoot` lays roots and grass over the join. `SOFT` lets the contact
  darkening die away: cut dead it drew a disc round every tree and stone.
- `by_world(m)` (T187): lay a stone's photo and its bands by the place in the world. By the object, a scan stretched into a slab drew its photo out
  into planks, and a scan's own z is not up, so moss and damp "by height" never came.
- A piece that wears its ground (T187's barrows, `MOOR`): match it in a game shot, not in the render, by mean colour and by grain (the standard
  deviation of a lit patch: the moor's is 22), because the game's shader pales high ground.
- Poly Haven "dry_quiver_leaf" looks like pale tentacles at game scale; don't use it.
  White porcelain vases glare; cannon_01 fails to import; tree models have
  1–17 M polygons (pine_tree_01 takes 100 s just to load).

- A spec edit belongs in the foreground, never inside a background render command: T138's draft 3 rendered the old
  specs because the edit's assert failed in a `&&`-less chain and the render ran on (its frames byte-identical to draft 2's).

- Poly Haven's API rejects default Python user agents; `tools/polyhaven.py`
  sends a generic one. OpenGameArt, Poly Haven, quaternius.com,
  quaternius.itch.io and itch.io are allowed in the `mir-reborn-v2` cloud
  environment. A free itch.io download (T52): the page's `csrf_token`, POST
  `<page>/download_url`, GET that link, then POST `<page>/file/<upload id>?source=view_game`
  (under the game's page, not the site root; the download page writes its attributes in any
  order). itch.io answers 429 to bursts: one request at a time. T114: `tools/itch.py` `download` does all this;
  `render_chars.py` `fetch_quaternius` fetches the two Quaternius packs into `tools/.cache/q_ubc` and `q_mco` when a set
  needs them (~25 s; since 2026-12-28 itch.io shows a "prove you are human" page instead, so it takes the owner's own copies from this repository's
  draft release "art-sources" through `gh`, `from_release`; Kaggle has no `gh`: give it the two folders), so a fresh clone and the Kaggle page render characters (their glTF names two normal maps the pack
  ships under other names, `*_Normal_png.png`: Blender's "Failed to load 2 image files" is harmless).
