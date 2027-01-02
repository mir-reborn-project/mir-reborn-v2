---
paths:
  - "hud.gd"
  - "edges.gd"
  - "start_screen.gd"
  - "tap_tip.gd"
  - "inventory.gd"
  - "inventory_ui.gd"
  - "shop_ui.gd"
  - "train_ui.gd"
  - "talent_ui.gd"
  - "quest_ui.gd"
  - "chat_ui.gd"
  - "ui_theme.gd"
  - "ui_orb.gdshader"
  - "dev_menu.gd"
  - "fps_label.gd"
  - "ui/**"
  - "tools/gen_ui.py"
  - "tools/render_icons.py"
  - "tools/render_portraits.py"
  - "tools/mockups/ui_preview.gd"
---

# The HUD, panels, the start screen and the bag

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## From CLAUDE.md's "Code map"

- `start_screen.gd` — class-pick screen (carved stone and gold) shown by `main.show_start_screen` at launch (tree paused; skipped when a test script runs the game); `inv.hero_class` and `inv.hero_gender` (`"m"`/`"f"`, Man and Woman buttons) are the choice; the figure is the set `figure_<class>_<g>`. The hero wears `hero_<class>_<g>_<look>` and `hero_w_<g>_<look>` (`hero_look.gd`); `main.gd` `hero_cast` plays `Cast` (or a talent's `"clip"`) facing the target, `damage_hero` plays `Hit` on a standing hero.

- `hud.gd` (T45) — the in-game HUD (stone and gold, built like the mock-up's `build_hud`): `main.update_ui` calls `hud.refresh()`; `rebuild_ability_row` calls `hud.rebuild_skills()`; `ability_buttons` is the HUD's id → ring Button map. T120: each ring shows its ability's rune, `ui/icon_<id>.png` (`tools/render_icons.py`), over 0.74 of the ring (the cooldown sweep's square), in place of its name (the name stays for an ability with no icon); the Talents panel keeps the names.

- `tap_tip.gd` (owner request, 2026-12-11: "the first press bring up a floating description box and the second
  press activate it") — a stone-and-gold box (`ui/panel.png`) a panel adds as its last child; an option's handler
  calls `tip.tap(key, button, title, text, hint)`: the first tap shows it above the option and returns false, a
  second tap of the same option returns true (act). Used by the talent tree (`talent_ui.gd` `_talent`: talents are
  never disabled now, only dimmed, and a closed one says why, `why_not`), the stone picker and Reset, the Training
  panel's name, Learn and Mark (`train_ui.gd` `_read`/`_act`) and the HUD's salts (`hud.gd`); a tap on a panel's
  back or closing it hides the box. The bag and the shop already select then act; the HUD's rings and potions act
  at once (combat). `tools/tests/skills.gd` presses twice.

- T140: stones of one id share a bag slot: `inv.counts` runs beside `bag` (`count_at(i)`, `count_of(id)`, `has_room(id)`, `clear_bag()`; `add`/`remove`/`sell`/`buy_back`/`equip` move one at a time through `_stow`/`_take`; `bag` stays one id a slot), the save keeps `counts` and folds an old save's loose stones into stacks; the bag and shop draw the count in the slot's corner (`InventoryUI.count_mark`); `skills.set_stone` takes one from a stack.

- `inventory.gd` (bag/gear/gold/potions, buy/sell/prices, saved to
  `user://save.json`), `inventory_ui.gd` (bag panel), `shop_ui.gd` (trade
  panel: wares left, your bag right; same look as the bag).

- T196, the picture's shape: it fills the screen (`project.godot`, aspect `expand`): 1280 × 720 at least, 1600 × 720 on a 20:9 phone,
  1280 × 960 on a 4:3 tablet, everything the same size. `edges.gd` (`main.edges`) is the one place that knows it. Everything is still placed by
  hand on a 1280 × 720 sheet: `edges.corner(parent, Edges.TR)` gives a holder tied to a corner (or `TOP`, `FOOT`, `MID`), `edges.hold(c, side)` ties
  one Control; the sides are counted inside the phone's safe area (its camera hole), the middle is the picture's. Whoever needs the size itself asks
  `Edges.view(node)` or `Edges.safe(node)`, never 1280 or 1600; `edges.changed` tells of a resize. In `hud.gd` `into` is the group being built. A new panel goes in
  `build_ui`'s list (it is held in the middle there) and stands in the middle of the sheet. The boss's bar is at the foot, between the salts and the rings: the
  one place free at every shape. `tools/tests/screen_fit.gd` holds all this.

- **The equipment window** (owner, 2027-01-01: "a AAA equipment window. All the conventional armour slots and an image of the hero"): `inventory_ui.gd`, still
  opened by the Bag tab, holds the hero, his fourteen slots (`Inventory.SLOTS`), his numbers (`main.hero_numbers`) and the bag. Read a slot through `inv.worn(slot)`,
  never `equipped[slot]`; `inv.slot_for(id)` says where a thing would go (a free ring finger, else the cheaper ring's). **Only weapon, chest and rings have
  items**; `data/items.gd`'s header says what one for another slot needs. His pictures are `ui/hero/` (`tools/render_portraits.py`, `hero_look.picture`): a body for
  each class, man or woman and armour look, and each weapon on the same canvas; loaded as the window opens and let go as it shuts. A piece for another slot is not
  drawn on him yet. The carvings in empty slots, `frame9.png` and `well9.png` are `python3 tools/gen_ui.py --equipment`. Keep the window's top right clear: the
  Dev and Note buttons lie over it at 16:9. `tools/tests/equipment.gd`, with a screen, saves three shots.

- Packs and sizes (owner, 2027-01-02): in the bag a second tap on a pack (or Open) opens it (`inventory_ui._tap_bag`), then lets go of it, so a third tap only reads the next. `InventoryUI.size_mark` puts S, M or L in a slot's top-left corner (an item's `"size"`). How near a slot's edge every item's picture comes is `UITheme.SLOT_AIR`. Odric's wares are on two
  tabs, Supplies and Gear (`shop_ui._tab_of`: worn or not), eighteen at most on each; Supplies is full. The bottles and packs are `python3 tools/render_items.py --bottles` (96 px; three sizes are one picture, drawn smaller by `InventoryUI.SHARE`, since the browser build stood at 229 of its 230 MB of textures: a ball of glass, no neck, a brown wooden cap, brown twine tied round its foot with the ends
  hanging); the Salts ring has one of its own, `items/salt.png`, and each salt a jar of its own (`JARS` in `render_items.py`: `salt_home` squat and amber under tied cloth, `salt_day` tall, six-sided and pale, `salt_drift` a leaning corked pear, green in bands), in the shop and in the ring's list, loaded as either opens.

- `fps_label.gd` (owner, 2026-12-27): "58 fps, low 31" between the Dev button and the minimap, in builds with the dev menu only: the last second's average, and the pace its longest
  frame alone would make. By the clock, not `delta`; 60 is the most (`run/max_fps`).
- T182: a panel calls `main.close_panels()` as it opens (add a new panel to it). `folk.beckons(n)` says whether a figure has
  the greeting clip. A portal with `"over": Rect2i` also takes a tap on that structure's picture (the lighthouse's stair).
- **How many pixels** (2026-12-26, the owner's phone ran hot): `run/max_fps` is 60, and `main.set_picture` draws the game at the screen's own resolution or, with
  "cooler", 720 high and scaled up: 44% of the pixels on a 2400x1080 phone, softer. Since 2026-12-27 (owner) a phone under 30 frames a second for 15 s gets "cooler" by itself (`logbook.pace`), says so and keeps it; the Dev menu's Hero → "Picture" goes auto, sharp, cooler, and a choice by hand is never changed. CI counts draw calls
  and memory, never what a pixel costs; the ground shader is about 70% of a frame there.
