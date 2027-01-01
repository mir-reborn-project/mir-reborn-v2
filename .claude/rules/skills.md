---
paths:
  - "skills.gd"
  - "talents.gd"
  - "stones.gd"
  - "abilities.gd"
  - "crew.gd"
  - "train_ui.gd"
  - "talent_ui.gd"
  - "data/{skills,talents,stones,builds,classes}.gd"
  - "tools/balance.py"
  - "tools/tests/{skills,stones,builds,classes,power}.gd"
  - "SKILLS.md"
---

# Classes, trainers, abilities, talents, stones and the Drowned Captain

Moved word for word from CLAUDE.md on 2026-12-17, so a session loads it only when it reads
or edits one of the files above (or when its card's `Read:` line names it). Add new notes
here, not to CLAUDE.md.

## From CLAUDE.md's "What the owner wants"

- Skills (owner, 2026-12-07: "Passive abilities. Each class needs a trainer. Abilities need to be learned
  and not selected. Talent trees need to improve the abilities", stones that add poison, freeze and scorch,
  self-healing from damage "without it being an entire talent tree", balanced, "unique playing styles for
  each class/build"): `SKILLS.md` is the design (a trainer each, four abilities and three passives learned
  for gold at a level and ranked by use, trees with a fork in every one, six stones set into abilities, a
  leech cap, nine named builds); `tools/balance.py` weighs the builds. PLAN's T121–T127, after Gate 14 (owner, 2026-12-10). Gate 15
  (2026-12-13): the trainers, builds and effects pass; leech too weak (T139: cap 3%, Bloodstone 9/14/18%),
  stones stack in the bag (T140), and the Drowned Captain's pool (T139: a second press jumps the hero back
  to where he was summoned, "like castling"). Gate 16: the Captain "works well"; the sailors near the foe you strike
  leap at it (PLAN's T148).

## From CLAUDE.md's "Code map"

- `data/classes.gd` — the three classes (Sellsword, Ashcaller, Saltbinder):
  start-screen text and ratings, kill power, base HP and mana.
  `ui_orb.gdshader` — liquid orb and tube gauges for HP and mana.

- `crew.gd` (owner request, 2026-12-03) — the Drowned Captain and his sailors, the Binding tree's familiar (EFFECTS.md 5d;
  Bind the Drowned is gone; the ability keeps the id `bind_drowned`, Grasping Deep replaced Two Bound). `main._ready` makes
  `crew` (`Crew.new(self)`); `use_ability` calls `crew.call_captain` (he rises on the nearest free tile; T139b, owner: the ring has two states: while he is up (`crew.up()`) a press is `crew.come()`, no mana, its own 10 s `pool_cd` (`data/skills.gd`): he and the sailors that stood sink and rise round the hero (their HP kept), roaring (`taunt_t` 0), and his old tile stays open 3 s as a pool (`pool_t`, `pool_tile`, `fx.hold_pool`) if within 12 tiles; a press then, `crew.can_jump()`/`jump()`, is free and sinks the hero to rise there, once (T152: `main.halt_hero()` ends any walk, strike or visit, killing the step's tween `step_tw`, which drew him back toward the step's end); the HUD's ring shows `pool_cd` while he is up; Long Binding, `talents.thrall_time`, gives no end; `main.load_map` carries him and his crew through a stair or portal, `crew.keep()`/`follow()`, a save does not); `crew.leap_at(m)` (T148, from `hero_hit_monster` and `use_ability`: sailors within 6 tiles of the foe leap: T156, each leap is 0.6 s, `LEAP_LIFT` 88 px, T155's `Leap` clip over it (`update_thrall` returns "Leap" while `leap_t`), dust at both ends; within 3 tiles one leap beside the foe, 4-6 tiles off two (3 tiles toward it, `_land` then beside it); the crew's shadow reads the sprite's `lift` meta so it stays on the floor; at most one leap a 2 s; the Captain stays; `tools/tests/classes.gd` `_t148`); `update_npcs` calls `crew.tick` (a sailor every
  `raise_every` s up to `crew_max`, the taunt, the hands); NPC kinds `captain` (the Drowned's set) and `sailor` (the
  skeleton set, sea-green) run `update_thrall`. Since 2027-01-01 the party's Saltbinder raises him too: `crew.whose` says for whom he stands (`party.md`). Monsters can now hit allies: `update_monsters` sets `m["aim"] =
  crew.aim_for(m)` (the Captain while `taunt_t`, a crew member beside it when the hero is out of reach) and walks to it;
  `resolve_tell` hands the blow to `crew.bite`; `slow_t` doubles a monster's step time (the hands). `fx.rise` brings each
  out of black water through `rise.gdshader`; `fx.sink`, `fx.hands`. `clear_thralls` sinks the crew. Numbers in
  `data/talents.gd` (`bind_drowned`, `grasping_deep`); tested in `tools/tests/classes.gd` ("PASS captain").

- Skills (T121, `SKILLS.md` sections 3-5): `data/skills.gd` holds `ABILITIES` (the nine abilities' rows, moved out of
  `data/talents.gd` `TREES`, whose trees lost their ability row), `LESSONS` per class (level, gold; the level-1 lesson is
  known from the start; the level-10 abilities wait for T122), the nine `PASSIVES`, `RANKS` (120 and 400 points, the
  lesson's level + 2 and + 5, +10% and +20% to the main number) and `REFUSE` (another class's trainer's line).
  `skills.gd` (`main.skills`, saved to `user://skills.json`): `learned`, `points`, `ranks`, `marked` (kill power's
  ability, marked in the Training panel; T141: an ability row's `"power"` makes its power move strikes, not a doubled
  cast: Cleave's (and Reaper's) `{"strikes": 2, "gap": 0.5, "crit": 0.30}` (T153), `use_ability` strikes once with the extra
  crit and leaves the rest in `strikes_due`, which `tick_strikes` (from `update_monsters`) lands on the foes still alive,
  each its own roll, floater, stones once and Deep Cut, with a second swing (owner, 2026-12-18: the hero's Attack clip and `fx.strike_again`, Cleave's whole effect again in crimson); dropped on death or
  `load_map`; `hero_roll`'s `more_crit`; T152: Salt Charm's `{"reach": 10, "spin": true}` stays doubled, `spin_hits` adds every
  live foe within 10 of the hero, each once at the charm's full number, no line of sight, Salt Shards' 60% dropped; `hero_cast`'s
  `spin` sets `spin_from` (the target's direction) and `update_hero` steps `facing` clockwise a Cast frame at a time
  (`spin_facing`), back on the target as the clip ends; `fx.salt_spin`: the Tithe ring turning once in `SPIN_TIME`
  (`rune_ring`'s `turn_t`), a crystal (`leap`, its `big` impact for the target) to each foe as his hand passes its
  direction, salt grains thrown out at the end); `knows`, `ability_ids()` (the HUD's rings, in lesson order), `marked_id`,
  `factor(id)` (the rank's bonus: `use_ability` multiplies damage, Iron Skin's and Ash Ward's time, Brine Mend's heal;
  `talents.thrall_mult` the Captain's share), `train(id, level)` (each cast that hits or takes effect earns its base
  cooldown; a rank-up emits `ranked`: a banner and the level-up sound), `learn(id, inv)`, `learn_free(level)`,
  `learn_all()` (Dev menu → Hero → Learn all), `teach`/`forget` (tests). `talents.gd` `has(<ability>)` asks it; an old
  `talents.json` holding an ability refunds every point and learns every lesson the level allows, free (`load_save`
  returns true; `main._ready` shows a banner). The trainers are `NPC_TYPES` `trainer_<class>` (`"train"`), recoloured
  sets: Brennick (`0`) in the smithy's open front, Wenna (`9`) by Chandler's door, Elowen (`;`) by Saltcooper's
  (`tools/town.py` `PEOPLE`); a tap (`folk.npc_at(p, "train")`, `train_with`, `open_trainer`) walks the hero over and opens
  `train_ui.gd` (built like `shop_ui.gd`). The passives' hooks in `main.gd`: Heavy Hand `hero_hit_monster`
  (`abilities.strikes`), Hold the Line and Ashen Hide `damage_hero` (`abilities.ashen_t`), Spoils of War and Tithe of
  the Dead `kill_monster` (`m["dot_kill"]` from `tick_rot`), Flame Script and Far Burning `use_ability`/`hero_roll`
  (`spell`), Lingering Salt `m["rot_t"]` (`skills.dot_factor`), Brine Blood Brine Mend and potions
  (`skills.heal_factor`).

- T122, the level-10 abilities: `sunder` (one foe, 300%, double under 30% HP), `cinder_step` (`abilities.cinder_tile`: the free tile within 4 farthest from the nearest foe; `main.step_to`; the tile left is in `main.smoulders`, ticked by `tick_smoulders`) and `bitter_mark` (`m["mark_t"]`/`mark_more`/`mark_dps`; `hurt_monster` adds `mark_more` to every source, the crew's too; `tick_mark` the salt, `m["raw"]` marks a tick that is not raised again); `fx.gd` `sunder`/`cinder_step`/`bitter_mark` (rendered at T126, below). Test: `classes.gd`.

- T123, the talent trees (`SKILLS.md` section 5): `data/talents.gd` `TREES`, nine trees of four rows (`"row"`), row 2 a
  fork (`"fork": true`; `row_above`, `fork_of`); `talents.gd` `can_buy` is `opened` (a rank in the row above) and not
  `locked` (the fork's other half bought, until a Reset); `load_save` refunds ranks that no longer fit (`valid`); a getter per
  talent (`cleave_mult`, `rush_range`, `mend_time`, `raise_every`, ...). `talent_ui.gd` draws a fork side by side, the
  locked half dimmed. Monsters' damage over time is one list, `m["dots"]` (`kind`, `dps`, `t`, `acc`; `main.gd`
  `add_dot`/`has_dot`/`tick_dots`: Marsh Rot's rot, Deep Cut's bleed, Searing Mark's burn; Creeping Blight's `creep`);
  Burning Ground's floor joins Cinder Step's in `smoulders` (each with its `dot`); `throw_back` (Backdraft), `burn_ground`,
  `rekindle`; Cleave strikes `abilities.front_tiles` (the three in front) unless Wide Arc or Reaper; HP a level is the
  class's `hp_per_level` (`data/classes.gd`). Test: `classes.gd` `_t123`.

- T124, stones (`SKILLS.md` sections 6-7): `data/stones.gd` (the six, `grade` numbers by rough / cut / polished, `LEECH_CAP`,
  `SELF_BUFFS` take only a Hagstone, the Strike none, `POWER` kill power's double, `ELITE_STONE`; `kind_of`/`grade_of`/`amount`),
  18 items `<stone>_<grade>` in `data/items.gd` (`slot: "stone"`, 40 / 120 / 300; `LOOT` rows `{"chance", "stone": grade}`;
  Den Mother's Fang `"leech"`), `data/monster_types.gd` `"resist"`. `skills.gd` `settings` (ring -> stone ids by socket;
  `sockets`, `stones_in`, `set_stone`/`take_out` with the bag, refused `in_combat`), saved in `skills.json`. `stones.gd`
  (`main.stones`): `on_hit(ring, m, dmg, power)` from the ability loop in `use_ability`, `hero_hit_monster` ("strike"), the
  crew's blows ("bind_drowned") and `tick_mark` (once a second); `on_cast` (the barrier; `absorb` first in `damage_hero`);
  poison and scorch are `add_dot` kinds (`add_dot` applies `resist`), `burst` from `kill_monster`, chill `m["chill"]`/
  `chill_t` through `slow()` (steps in `update_monsters`, bites in `resolve_tell`), freeze `stun_t` + `frozen_t`, `arc`
  (`fx.bolt`), `leech` (a bank refilled at the cap); the statuses tint the sprite's `self_modulate` (`tick_monster`), so
  feedback's flashes keep `modulate`. `hurt_monster` returns what it dealt. The talent panel's top row (`talent_ui.gd`
  `_stones`, `_tap`): each ring's sockets, a tap lists the bag's stones; the HUD's rings show theirs as cabochons.
  Icons: `tools/render_items.py --stones` (`STONES`, `GRADES`: a grade is size and finish in one fixed frame).

- T130 Press Gang (`SKILLS.md` section 5: row 4 of Binding is a fork with Grasping Deep): a kill by a crew member's blow
  (`folk.update_npcs`; not by stones or dots) calls `crew.on_kill`; 0.8 s later `crew._rise` makes an NPC `turned` in the
  monster's set, scale and arms, drained by `turned.gdshader` (`spr` meta `rest_mat`, which `fx.rise` restores). Numbers in
  `data/talents.gd` `press_gang`; its bar and name are `main.turned_bar` (Dev menu → Hero). The turned don't follow through
  stairs. Test: `classes.gd` `_t130` (floor 2's gauntlet: 8 of 8 in 18 s).

- Mana (T44): `main.gd` `hero_mp`/`max_mp()`; abilities cost `"mana"` (`data/talents.gd`); Mana Tonic (`inv.tonics`, key E).

- T181: `data/skills.gd` `"no_mark"` (Cinder Step; `skills.markable`, no Mark button); its reach is `skills.step_reach()`
  (4/5/6, and in `skills.text_of`); Bitter Mark's salt runs on `m["salt_t"]` (Lingering Salt), the +20% on `mark_t`; a
  saved hero's class and body are locked on the start screen. A floor's dead wait while the hero is within 8 of home.

- T182: the crew never stand on a portal's tile (`crew.may_stand`, `path_round`), change places with a hero only they shut in
  (`crew.way_through`/`give_way`; `path_to(.., true)` walks through them), never sleep (left beyond `AI_SLEEP` they rise beside
  him), and a talent Reset caps Long Binding's Captain at his 40 s (`crew.on_talents`).
