extends Node2D

const VERSION := "v0.0.1"
const DEV_MENU := true   # the phone dev menu (dev_menu.gd); false hides its button
const TILE_W := 96
const TILE_H := 64
const STEP_TIME := 0.28       # s a tile, about 13 km/h: a jog in his gear (owner, 2026-12-23; 0.18 was a sprint). A diagonal takes 1.41x: one speed every way
const WALL_H := 44.0

const GROUND_DROP := 4.0
const IDLE_FPS := 12.0
const RUN_FPS := 30.0
const TURN_TIME := 0.033      # s each facing between shows as he turns: an about-turn takes 0.1 s
const HERO_RUN_FPS := 30.0    # his clip at its own speed, 164 steps a minute, two frames a picture at 60 (owner, 2026-12-27: at 22, 120 steps, "slowed down", "uncanny"); it is a runner's stride, so his feet slide
const ATTACK_FPS := 30.0
# The blow (owner, 2026-12-25; feel.md): it counts on the swing's picture where the blade reaches the foe, not at the
# clip's middle; both hold still for BLOW_HOLD, and the clip then makes that up, so a swing takes as long as before.
const BLOW_FRAME := 5          # every hero weapon's, both bodies (tools/fight_check.py `reach`)
const BLOW_HOLD := 0.08
const CATCH_UP := 0.25         # the share faster the clip runs until the hold is made up
const RUN_CATCH := 0.6         # T199: the same for a man struck as he runs: his legs hurry through the bent stride he was held in
const GIVE_PX := 16.0          # a struck foe gives: pushed this far from the blow, leaning GIVE_LEAN with it, over GIVE_TIME
const GIVE_LEAN := 0.26
const FLINCH_FPS := 30.0        # a set with a Hit clip (tools/flinch.py) flinches instead of leaning, pushed
const FLINCH_PX := 14.0         # this far; less, and he seems to stay in the blow
const GIVE_TIME := 0.36
const DEATH_FPS := 20.0
const APPEAR_FPS := 24.0

# Character sprites: packed by tools/pack_sprites.py into sprites/<set>/<Anim>_<dir>.png;
# Sprites.SPRITES holds each sheet's layout and where the feet are.
const Sprites := preload("res://data/sprites.gd")
const Props := preload("res://data/props.gd")

const Maps := preload("res://data/maps.gd")
const Dungeons := preload("res://data/dungeons.gd")   # T133: the first floors are generated too
const MonsterTypes := preload("res://data/monster_types.gd")
const Items := preload("res://data/items.gd")
const Inventory := preload("res://inventory.gd")
const Quests := preload("res://quests.gd")
const InventoryUI := preload("res://inventory_ui.gd")
const Hud := preload("res://hud.gd")
const ShopUI := preload("res://shop_ui.gd")
const Skills := preload("res://skills.gd")      # T121: lessons, ranks, passives
const TrainUI := preload("res://train_ui.gd")  # T121: the trainer's panel
const Boat := preload("res://boat.gd")   # T100c
const OutsideView := preload("res://outside_view.gd")   # T128
const DevMenu := preload("res://dev_menu.gd")
const FpsLabel := preload("res://fps_label.gd")
const VoiceNote := preload("res://voice_note.gd")
const QuestUI := preload("res://quest_ui.gd")
const PartyUI := preload("res://party_ui.gd")   # T201
const TalentUI := preload("res://talent_ui.gd")
const Talents := preload("res://talents.gd")
const Abilities := preload("res://abilities.gd")
const Fx := preload("res://fx.gd")   # strike and spell effects in motion (EFFECTS.md)
const Crew := preload("res://crew.gd")   # the Drowned Captain and his crew (owner, 2026-12-03)
const Stones := preload("res://stones.gd")   # T124: the stones' riders
const Feedback := preload("res://feedback.gd")
const Edges := preload("res://edges.gd")     # T196: the picture's shape
const Logbook := preload("res://logbook.gd")
const World := preload("res://world.gd")
const Sound := preload("res://sound.gd")
const DayNight := preload("res://daynight.gd")
const ChatUI := preload("res://chat_ui.gd")
const Chatter := preload("res://data/chatter.gd")
const Classes := preload("res://data/classes.gd")
const NpcTypes := preload("res://data/npc_types.gd")
const NPC_TYPES := NpcTypes.NPC_TYPES
const Monsters := preload("res://monsters.gd")
const Npcs := preload("res://npcs.gd")
const Painter := preload("res://painter.gd")
const Minimap := preload("res://minimap.gd")
const Torch := preload("res://torch.gd")

# Placeholder numbers: tune by playing
const HERO_MAX_HP := 80
const HERO_DMG_MIN := 4
const HERO_DMG_MAX := 8
const HERO_RESPAWN := 3.0
const REGEN_DELAY := 4.0      # seconds without taking damage before regen starts
const REGEN_RATE := 6.0       # HP per second once regenerating
const SALT_CAST := 2.0   # T69: seconds to read a salt; a hit breaks it
const SALT_DRIFT_MIN := 30   # tiles the Drifting Salt carries you at least
const POTION_HEAL := 25
const POTION_COOLDOWN := 1.5
const TONIC_RESTORE := 30
const MP_REGEN_BASE := 0.5    # mana per second, plus MP_REGEN_PCT of max
const MP_REGEN_PCT := 0.02

const HeroLook := preload("res://hero_look.gd")
const SHEET_KEEP := 30.0    # seconds a sprite sheet nothing shows is kept (release_sheets)
const SHEET_SWEEP := 3.0    # ... and how often it looks
const AI_SLEEP := 20        # monsters/NPCs further than this (tiles) don't think
var turned_bar := NpcTypes.TURNED_BAR   # T130: their HP bar and name (the Dev menu's)
const PROP_BASE := 12.0     # px from a prop image's bottom edge to the tile centre (a prop sprite with no anchor in data/props.gd)
const SLICE_W := 16         # building sprites are cut into columns this wide for depth sorting

const TRADE_RANGE := 1       # tiles from the merchant at which the trade panel opens
const TRADE_LEAVE := 3       # walking further than this closes it
const LightingShader := preload("res://lighting.gdshader")
const PaletteLut := preload("res://tiles/palette_lut.png")


# Calls a draw function on the main script with this node as the canvas.
class DrawLayer extends Node2D:
	var fn: Callable

	func _draw() -> void:
		fn.call(self)


var map_id := ""
var map_def: Dictionary = {}
var map_w := 0
var map_h := 0
var astar: AStarGrid2D
var floor_tiles: Array[Vector2i] = []
var markers := {}
var portals: Array = []
var cleared := false
var wall_nodes: Array = []   # walls and props, freed on map change
var torches: Array = []
var map_lights: Array = []   # fixed warm lights a map lists under "lights" (hearth, candles)
var lamp_glows: Array = []   # glow holders on lantern glass, one per lamppost
var door_lamps: Array = []   # T90: world positions of the lit door lanterns' glass (day_night maps)
var lamps: Array = []   # world positions of lampposts and the lighthouse light (day_night maps)
var daynight = DayNight.new()
# The code beside this file: each part holds how it works, the game's state stays here (`game.monsters`, `game.npcs`...)
var world := World.new()      # T59: the map (world.gd)
var mobs := Monsters.new()    # monsters and bosses (monsters.gd)
var folk := Npcs.new()        # townsfolk, sentries, animals, the crew's steps (npcs.gd)
var painter := Painter.new()  # what is drawn each frame over the map (painter.gd)
var ground_items: Array = []
var item_icons := {}
var last_pickup_tile := Vector2i(-1, -1)
var inv = Inventory.new()
var bag_ui: Control
var shop_ui: Control
var train_ui: Control
var dev_menu: Control
var god_mode := false   # dev menu: damage_hero does nothing
var fps_label: Label
var voice_note: Button      # the Note button (voice_note.gd)
var hero_run_fps := HERO_RUN_FPS   # dev menu: Hero -> Run legs
var quest_ui: Control
var party_ui: Control
var chat_ui: Control
var talent_ui: Control
var smoulders := []   # Cinder Step: {tile, t, acc, dot} (T122); Burning Ground's floor too (T123)
var blows_due := []     # an ability's blows on their way: {t (s left), cast, m, mult, crit, main} (land_blow)
var strikes_due := []   # T141: Cleave's power move, its later strikes {id, t, gap, left, crit, foes: [[m, mult]]}
var abilities
var feedback := Feedback.new()
var fx: Node2D   # fx.gd, made in _ready
var crew = Crew.new(self)   # crew.gd
var light = preload("res://light.gd").new(self)   # T211: the candle or crystal he sees by
var run_back = preload("res://run_back.gd").new(self)   # T204: death, and the way back from the chapel
var party = preload("res://party.gd").new(self)   # T201: the Tarred Gull's regulars, in a dungeon
var guard_yard = preload("res://guard_yard.gd").new(self)   # T129c: the barracks' yard, shut until leave
var shallows = preload("res://shallows.gd").new(self)   # T205: whoever wades, drawn as deep as the floor
var trade_road = preload("res://trade_road.gd").new(self)   # trade_road.gd (T129a): the traders and the patrol
var stones = Stones.new(self)   # stones.gd (T124)
var crystals = preload("res://crystals.gd").new(self)     # crystals.gd: the dungeons' glowing crystals, and the light under their drop-offs
var landmarks = preload("res://landmarks.gd").new(self)   # landmarks.gd (T137): the landmark rooms' lore and chests
var sound := Sound.new()
var ability_buttons := {}
var talents = Talents.new()
var skills = Skills.new()
var quests = Quests.new()
var quest_with = null        # quest-giver NPC the hero is walking to
var party_with = null        # Marta, when he is walking to her (T201)
var chat_with = null         # villager the hero tapped to talk to
var ferry_with = null        # boatman the hero is walking to (T100c)
var boat: Control            # boat.gd: the crossing's offer and fade
var outside: CanvasLayer     # outside_view.gd: the town round a room (T128)
var train_with = null        # trainer NPC the hero is walking to (T121)
var trade_with = null        # merchant NPC the hero is walking to / trading with
var theme := {}
var decals: Array = []
var glows: Array = []
var ground: PackedInt32Array      # per tile: index into ground_names, -1 = nothing
var ground_names: Array[String] = []
var ground_spans: PackedFloat32Array  # per ground index: tiles covered by one texture
var chunk_nodes: Array = []
var splat_mat: ShaderMaterial    # ground.gdshader, when the map has "splat"
var logbook: Logbook            # the notes of a run that was cut off
var edges := Edges.new()        # T196: what ties the HUD to the picture's sides
# Sun shadows (maps with "sun"): every prop, building column, wall block and actor
# gets a flattened, slanted black copy on the ground. They are drawn into one
# CanvasGroup and faded together, so overlapping shadows never double-darken.
var shadow_root: CanvasGroup
var laid_root: Node2D       # T192: flat stones he walks over: above the shadows, under every actor
var sun := Vector2.ZERO          # ground offset per px of height (0 = no sun on this map)
var actor_shadows: Array = []    # [sprite, its shadow], synced every frame
var shadow_polys: Array = []     # building shadow outlines, meshed with the wall blocks
var shadow_tint := Color.BLACK   # colour of the shadows (maps can make them cool blue-black)
const SHADE := 0.8               # darkness of a full shadow inside the layer; matches K_SUN in tools/render_props3d.py
var water_tiles: Array[Vector2i] = []
var props_by_tile := {}
var tall_props: Array = []      # [sprite, Rect2 of its image in the world]: props tall enough to hide the hero
var faded: Array = []
var buildings: Array = []   # {rect: Rect2i, slices: [Sprite2D]}
var npcs: Array = []
var bolts: Array = []
var mend_acc := 0.0
var mend_rate := 0.0
var mend_left := 0.0   # Brine Mend heal still to pay out (T50)
var fire_rings: Array = []   # Flashfire rings (T49): {age, range}
var water_root: Node2D
var ground_root: Node2D
var decal_root: Node2D
var deck_root: Node2D       # T178: the small bridges' decks: over the ground and its decals, under every shadow
var fx_layer: DrawLayer
var minimap: Minimap
var map_view: Minimap          # the Map tab: the whole map
var light_rect: ColorRect
var light_mat: ShaderMaterial

var player := Vector2i.ZERO
var target := Vector2i.ZERO:   # T169: setting it chooses, so a door he then stands on takes him; stand_here() doesn't choose
	set(v):
		target = v
		door_shut = Vector2i(-1, -1)
var door_shut := Vector2i(-1, -1)   # T169: the tile he stopped on without choosing it: its door leaves him be
var moving := false
var shown := "180"      # the facing the hero is drawn in (turn_shown)
var turn_t := 0.0
var step_over := 0.0        # s of the last frame left when he reached his tile: the next step starts with them, or he hitches at every tile (2026-12-27)
var step_tw: Tween = null   # T152: the step's tween (start_step), so halt_hero can stop it
var slide_tw: Tween = null  # T169: a rush's or a blink's
var draw_grid := Vector2.ZERO
var behind_start := true   # T169: until the start screen is gone (resume_position)
var elev = null      # heights on a map with "heights" (elevation.gd; a test, owner request 2026-12-04), else null
var camera: Camera2D
var actors: Node2D
var overlay: Node2D
var hero: Sprite2D
var hero_weapon: Sprite2D  # weapon overlay, child of `hero` (hero_look.gd)
var hero_body_set := "hero_sellsword_m_bare"
var hero_weapon_set := ""
var hero_helm: Sprite2D    # T219: the helmet the same way, under the weapon: a raised blade passes before it
var hero_helm_set := ""
var cast_clip := "Cast"   # T78: the clip an ability plays ("Cast", or the talent's "clip")
var cast_t := 0.0        # seconds left of that clip
var spin_from := ""      # T152: while Salt Charm's power move spins him, the target's direction ("" otherwise)
var hit_t := 0.0         # seconds left of the Hit clip
var hero_give := Vector2.ZERO   # the push he was given (1: the whole of it), from where he was then, and how long ago
var hero_give_from := Vector2.ZERO
var hero_give_t := GIVE_TIME
var hero_reels := false         # whether it came with his recoil: then it is FLINCH_PX and no lean, and the clip holds it (update_hero)
var hero_lean := GIVE_LEAN      # how far he leans with it: further as he runs, bent forward
var steady_t := 0.0      # till a blow is felt in full again
const CAST_FPS := 14.0
const HIT_FPS := 30.0         # his recoil (tools/recoil.py): 0.4 s with the hold
const HERO_GIVE_SOFT := 0.35  # T195: a blow that follows another within Crew.FLINCH_EVERY moves the hero only this share as far
const RUN_LEAN := 0.38         # T199: struck as he runs he leans this far back from the blow, not GIVE_LEAN
const NOWHERE := Vector2.INF  # damage_hero's `from` for a hurt that comes from no place (rot, a burn)
const HURT_GLOW := Color(2.4, 1.25, 1.1)   # T199: his own colours brighter, red the most; under 1 it would take some away, a dark shape on a dark floor
var title_label: Label
var hud: Hud
var banner: Label
var banner_queue: Array[String] = []
var banner_urgent := false
var banner_t := 0.0
var facing := "180"
var anim := "Idle"
var anim_time := 0.0
var tex_cache := {}
var sheet_used := {}      # the same keys: when each was last asked for, by sheet_clock (release_sheets)
var sheet_clock := 0.0    # seconds played
var sheet_sweep := 0.0    # when release_sheets looks next

var hero_hp := HERO_MAX_HP
var hero_dead := false
var dead_time := 0.0
var since_hit := 99.0
var regen_acc := 0.0
var potion_cd := 0.0
var salt_id := ""         # T69: the salt being read ("" none)
var salt_t := 0.0         # seconds left of that reading
var hero_mp := 30
var mp_acc := 0.0
var attacking := false
var attack_hit_done := false
var hold_t := 0.0        # s his clip still holds on a blow
var hold_owed := 0.0     # s of it the clip has yet to make up
var attack_target = null
var monsters: Array = []
var floaters: Array = []
var flashes: Array = []


# ---------------------------------------------------------------- helpers

func grid_to_screen(g: Vector2) -> Vector2:
	var p := Vector2((g.x - g.y) * TILE_W * 0.5, (g.x + g.y) * TILE_H * 0.5)
	return p if elev == null else p - Vector2(0, elev.over(g))      # (T178: on a bridge, its deck)


func screen_to_grid(p: Vector2) -> Vector2i:
	var g := flat_grid(p)
	if elev != null:      # heights only lift: u (x - y) is p's, and the ground's screen y grows with v (x + y) (elevation.gd's
		var deck = elev.deck_tile(flat_grid, p)      # (T178: a bridge's deck lies over whatever is under it)
		if deck != null:
			return deck
		var u := g.x - g.y    # cap), so search v from the flat guess down-screen for the lifted ground under p
		var lo := g.x + g.y
		var hi := lo + 80.0
		for _i in 22:
			var mid := (lo + hi) * 0.5
			if mid * TILE_H * 0.5 - elev.lift(Vector2((u + mid) * 0.5, (mid - u) * 0.5)) < p.y:
				lo = mid
			else:
				hi = mid
		g = Vector2((u + lo) * 0.5, (lo - u) * 0.5)
	return Vector2i(roundi(g.x), roundi(g.y))


func flat_grid(p: Vector2) -> Vector2:
	return Vector2((p.x / (TILE_W * 0.5) + p.y / (TILE_H * 0.5)) * 0.5, (p.y / (TILE_H * 0.5) - p.x / (TILE_W * 0.5)) * 0.5)


func cheb(d: Vector2i) -> int:
	return maxi(absi(d.x), absi(d.y))


func dir_name(step: Vector2i) -> String:
	var v := Vector2((step.x - step.y) * TILE_W * 0.5, (step.x + step.y) * TILE_H * 0.5)   # a step, never lifted
	var ang := rad_to_deg(atan2(v.x, -v.y))
	var idx := roundi(ang / 45.0)
	return "%03d" % (posmod(idx, 8) * 45)


func sprite_meta(set_id: String, a: String, dir: String):
	return Sprites.SPRITES.get(set_id, {}).get(a + "_" + dir)


func get_tex(set_id: String, a: String, dir: String) -> Texture2D:
	var key := set_id + "_" + a + "_" + dir
	sheet_used[key] = sheet_clock
	if not tex_cache.has(key):
		var path := "res://sprites/%s/%s_%s.png" % [set_id, a, dir]
		tex_cache[key] = load(path) if sprite_meta(set_id, a, dir) != null and ResourceLoader.exists(path) else null
	return tex_cache[key]


# 2026-12-27 (the owner's phone: a crash after a while): every sheet a creature had ever shown stayed until the next map, 63 MB more
# in two and a half minutes' walk of the browser build. Now one nothing has shown for SHEET_KEEP goes, and a creature asleep (past
# AI_SLEEP, well off the screen) holds none: it takes one again the frame it wakes. The hero's own stay (load_turns).
func release_sheets(delta: float) -> void:
	sheet_clock += delta
	if sheet_clock < sheet_sweep:
		return
	sheet_sweep = sheet_clock + SHEET_SWEEP
	for list: Array in [monsters, npcs]:
		for n: Dictionary in list:
			if cheb(n["pos"] - player) > AI_SLEEP and is_instance_valid(n["spr"]):
				var spr: Sprite2D = n["spr"]
				spr.texture = null
				var over := spr.get_node_or_null("Arms") as Sprite2D
				if over != null:
					over.texture = null
	for pair: Array in actor_shadows:
		if is_instance_valid(pair[0]) and is_instance_valid(pair[1]) and (pair[0] as Sprite2D).texture == null:
			(pair[1] as Sprite2D).texture = null
	for key: String in tex_cache.keys():
		if sheet_clock - float(sheet_used.get(key, 0.0)) > SHEET_KEEP and not key.begins_with(hero_body_set + "_") \
				and (hero_weapon_set == "" or not key.begins_with(hero_weapon_set + "_")) \
				and (hero_helm_set == "" or not key.begins_with(hero_helm_set + "_")):
			tex_cache.erase(key)
			sheet_used.erase(key)


# Shows the right frame of a sheet. Returns progress (1.0 = one full pass).
func show_frame(spr: Sprite2D, set_id: String, a: String, dir: String, t: float, fps: float, loop: bool) -> float:
	var meta = sprite_meta(set_id, a, dir)
	var tex := get_tex(set_id, a, dir)
	if tex == null or meta == null:
		spr.visible = false
		return t * fps / 16.0  # keep timing-driven logic working without sprites
	var w: int = meta[0]
	var h: int = meta[1]
	var total: int = meta[2]
	var cols: int = meta[3]
	spr.visible = true
	spr.texture = tex
	spr.centered = false
	spr.region_enabled = true
	var f := int(t * fps)
	var progress := float(f) / total
	if loop:
		f = f % total
	else:
		f = mini(f, total - 1)
	spr.region_rect = Rect2((f % cols) * w, (f / cols) * h, w, h)
	var oy = meta[5]
	spr.offset = Vector2(meta[4], oy[f] if oy is Array else oy)
	return progress


# T131: the arms and grave goods over a Bones' or a sailor's body: the same frame of the overlay set, on a child
# made the first time (it shares the body's place and rising shader, and half its `tint`: a sea-green sailor's scarf
# still shows its own colour).
func show_arms(spr: Sprite2D, arms: String, tint: Color, a: String, dir: String, t: float, fps: float, loop: bool) -> void:
	var over := show_over(spr, MonsterTypes.ARMS[arms]["set"], a, dir, t, fps, loop)
	var half := tint.lerp(Color.WHITE, 0.5)
	over.self_modulate = spr.self_modulate * Color(half.r / tint.r, half.g / tint.g, half.b / tint.b)   # and the statuses' tint (stones.gd)


# The same frame of another set on that child: the arms, or a weapon in the fist of one of the party (T201).
func show_over(spr: Sprite2D, set_id: String, a: String, dir: String, t: float, fps: float, loop: bool) -> Sprite2D:
	var over := spr.get_node_or_null("Arms") as Sprite2D
	if over == null:
		over = Sprite2D.new()
		over.name = "Arms"
		over.use_parent_material = true
		spr.add_child(over)
	show_frame(over, set_id, a, dir, t, fps, loop)
	return over


func arms_of(m: Dictionary) -> Dictionary:
	return MonsterTypes.ARMS.get(m.get("arms", ""), {})


func is_solid(t: Vector2i) -> bool:
	if t.x < 0 or t.y < 0 or t.x >= map_w or t.y >= map_h:
		return true
	return astar.is_point_solid(t)


func tile_free(t: Vector2i) -> bool:
	if is_solid(t) or t == player:
		return false
	for m: Dictionary in monsters:
		if m["alive"] and m["pos"] == t:
			return false
	for n: Dictionary in npcs:
		if n["pos"] == t:
			return false
	return true


# A* path that treats other actors as obstacles (except the two ends).
func path_to(from: Vector2i, to: Vector2i, through_crew := false) -> Array[Vector2i]:
	var blocked: Array[Vector2i] = []
	var occupied: Array[Vector2i] = [player]
	for m: Dictionary in monsters:
		if m["alive"] and cheb(m["pos"] - from) < 30:
			occupied.append(m["pos"])
	for n: Dictionary in npcs:
		if cheb(n["pos"] - from) < 30 and not (through_crew and n["kind"] in Crew.KINDS):
			occupied.append(n["pos"])
	for p in occupied:
		if p != from and p != to and not astar.is_point_solid(p):
			astar.set_point_solid(p, true)
			blocked.append(p)
	var path := astar.get_id_path(from, to, true)
	for p in blocked:
		astar.set_point_solid(p, false)
	return path


func add_floater(pos: Vector2, text: String, col: Color, pop := false, small := false) -> void:      # small: the party's (T202)
	for f: Dictionary in (floaters if small else []):      # whoever of them strikes it, a foe wears one number of theirs at a time: they add up
		if f["small"] and f["col"] == col and f["age"] < 0.5 and f["pos"].distance_to(pos) < 40.0:
			f["text"] = "%+d" % (int(f["text"]) + int(text))
			return
	var aside := 0.0      # T201: four strike one foe: a number is drawn beside the last, not on it ("pos" stays whose it is)
	for by: float in [0.0, 54.0, -54.0, 108.0]:
		aside = by
		if not floaters.any(func(f: Dictionary) -> bool: return absf(f["pos"].x + f["aside"] - pos.x - by) < 50.0 and absf(f["pos"].y - f["age"] * 40.0 - pos.y) < 24.0):
			break
	floaters.append({"pos": pos, "aside": aside, "text": text, "col": col, "age": 0.0, "pop": pop, "small": small})


# T170: a banner waits for the one on screen instead of replacing it. An `urgent` one (a boss's warning, the answer to a
# tap) shows at once; a plain one it cuts off comes back after it.
func show_banner(text: String, urgent := false) -> void:
	var showing := banner_t > 0.0 and banner.text != ""
	if showing and text != banner.text:
		if not urgent:
			if not banner_queue.has(text):
				banner_queue.append(text)
			return
		if not banner_urgent:
			banner_queue.push_front(banner.text)
	banner_queue.erase(text)
	banner.text = text
	banner_urgent = urgent
	banner_t = 2.5


func tile_rand(t: Vector2i) -> float:
	return fposmod(sin(t.x * 12.9898 + t.y * 78.233) * 43758.5453, 1.0)


# Smooth noise over the map (0..1), the same every visit: bilinear blend of
# tile_rand on a lattice `cell` tiles apart. For clumping ground cover.
func patch_noise(t: Vector2i, cell: float) -> float:
	var p := Vector2(t) / cell
	var i := Vector2i(floori(p.x), floori(p.y))
	var f := p - Vector2(i)
	f = f * f * (Vector2(3, 3) - 2.0 * f)
	var o := Vector2i(911, 577)
	var a := lerpf(tile_rand(i + o), tile_rand(i + o + Vector2i(1, 0)), f.x)
	var b := lerpf(tile_rand(i + o + Vector2i(0, 1)), tile_rand(i + o + Vector2i(1, 1)), f.x)
	return lerpf(a, b, f.y)


func pick(list: Array, rng: RandomNumberGenerator):
	return list[rng.randi() % list.size()]


func try_tex(path: String) -> Texture2D:
	return load(path) if ResourceLoader.exists(path) else null


# For sprites rendered from 3D models (data/props.gd): the pixel that sits on the
# tile centre, as a Vector2; null for hand-drawn sprites, which use PROP_BASE.
func sprite_anchor(tex: Texture2D):
	var a = Props.ANCHORS.get("%s/%s" % [theme["id"], theme["stem"].get(tex, "")])
	return Vector2(a[0], a[1]) if a != null else null


# The scale a 3D-rendered sprite is stored at (its anchor's third number; the plaza's
# stalls and props are 1.5, drawn at 1/1.5 so they land 1:1 on the phone): 1.0 if none.
func sprite_scale(tex: Texture2D) -> float:
	var a = Props.ANCHORS.get("%s/%s" % [theme["id"], theme["stem"].get(tex, "")])
	return float(a[2]) if a != null and a.size() > 2 else 1.0


func ttex(tex_name: String) -> Texture2D:
	if tex_name == "":
		return null
	var cache: Dictionary = theme["tex"]
	if not cache.has(tex_name):
		cache[tex_name] = try_tex(theme["dir"] + tex_name + ".png")
	return cache[tex_name]


# Average colour of a texture, for the minimap.
func tex_colour(tex_name: String) -> Color:
	var avg: Dictionary = theme["avg"]
	if not avg.has(tex_name):
		var t := ttex(tex_name)
		var c := Color(0.4, 0.4, 0.4)
		if t != null:
			var img := t.get_image()
			if img != null:
				if img.is_compressed():
					img.decompress()
				img.resize(1, 1, Image.INTERPOLATE_BILINEAR)
				c = img.get_pixel(0, 0)
		avg[tex_name] = c
	return avg[tex_name]


# ---------------------------------------------------------------- setup

func _ready() -> void:
	world.game = self
	mobs.game = self
	folk.game = self
	painter.game = self
	# T187: a CanvasGroup (shadow_root) is drawn through a copy of the window's buffer, which holds 2 bits of alpha while the window is
	# opaque: every soft shadow came out in four flat steps with hard edges. See-through it holds 8, in the same memory. It is
	# then cleared to nothing, so the dark behind everything is a rectangle of its own.
	get_viewport().transparent_bg = true
	var behind := CanvasLayer.new()
	behind.layer = -100
	add_child(behind)
	var dark := ColorRect.new()
	dark.color = Color(0.03, 0.025, 0.025)
	dark.set_anchors_preset(Control.PRESET_FULL_RECT)
	dark.mouse_filter = Control.MOUSE_FILTER_IGNORE
	behind.add_child(dark)
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED  # floor textures wrap across tiles
	add_child(sound)
	camera = Camera2D.new()
	add_child(camera)
	camera.make_current()
	# Ground in three layers under the actors: animated water, static ground, effects.
	water_root = Node2D.new()
	add_child(water_root)
	ground_root = Node2D.new()
	add_child(ground_root)
	decal_root = Node2D.new()
	add_child(decal_root)
	deck_root = Node2D.new()
	add_child(deck_root)
	shadow_root = CanvasGroup.new()
	shadow_root.fit_margin = 0.0
	shadow_root.clear_margin = 0.0
	add_child(shadow_root)
	laid_root = Node2D.new()
	add_child(laid_root)
	fx_layer = DrawLayer.new()
	fx_layer.fn = painter.draw_fx
	add_child(fx_layer)
	actors = Node2D.new()
	actors.y_sort_enabled = true
	actors.texture_repeat = CanvasItem.TEXTURE_REPEAT_DISABLED  # sprite sheets must not wrap
	add_child(actors)
	hero = Sprite2D.new()
	hero.visible = false
	actors.add_child(hero)
	hero_helm = Sprite2D.new()
	hero.add_child(hero_helm)
	hero_weapon = Sprite2D.new()  # child of the hero: shares his modulate and position
	hero.add_child(hero_weapon)
	add_actor_shadow(hero)
	# Darkness and lights: one full-screen pass multiplied over the world.
	var light_layer := CanvasLayer.new()
	light_layer.layer = 1
	add_child(light_layer)
	light_rect = ColorRect.new()
	light_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	light_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	light_mat = ShaderMaterial.new()
	light_mat.shader = LightingShader
	light_rect.material = light_mat
	# T94b: the lookup is an imported resource (its .import is lossless: VRAM compression would blur the cube); an
	# exported build holds no PNG file to read, only the imported version
	light_mat.set_shader_parameter("palette_lut", PaletteLut)
	light_layer.add_child(light_rect)
	crystals.setup()
	outside = OutsideView.new()     # T128: over the lighting pass, under the HP bars
	outside.setup(self)
	add_child(outside)
	# HP bars and damage numbers: above sprites and darkness, but still in world space
	var overlay_layer := CanvasLayer.new()
	overlay_layer.layer = 2
	overlay_layer.follow_viewport_enabled = true
	add_child(overlay_layer)
	overlay = Node2D.new()
	overlay_layer.add_child(overlay)
	overlay.draw.connect(painter.draw_overlay)
	fx = Fx.new()
	add_child(fx)
	fx.setup(self)
	inv.load_save()
	set_picture()
	# T169: behind the start screen the hero stands on the plaza, but the save keeps the place it was loaded with
	inv.where = func() -> Array: return [inv.saved_map, inv.saved_tile] if behind_start else [map_id, player]
	refresh_hero_look()
	inv.changed.connect(refresh_hero_look)
	quests.have = func(id: String) -> int: return inv.count_of(id)
	quests.load_save()
	talents.class_of = func() -> String: return inv.hero_class
	skills.class_of = func() -> String: return inv.hero_class
	talents.changed.connect(crew.on_talents)
	skills.in_combat = stones.in_combat   # T124: stones are set out of combat
	skills.load_save()
	talents.skills = skills
	var migrated: bool = talents.load_save(inv.level)   # T121: an old save's abilities become lessons, free
	if migrated:
		skills.learn_free(inv.level)
	abilities = Abilities.new(talents)
	abilities.free_tile = func(t: Vector2i) -> bool: return tile_free(t) and not guard_yard.keeps_out(t)
	talents.changed.connect(func(): hero_hp = mini(hero_hp, max_hp()); hero_mp = mini(hero_mp, max_mp()))
	talents.changed.connect(rebuild_ability_row)
	skills.changed.connect(rebuild_ability_row)
	skills.ranked.connect(func(id: String, r: int) -> void:
		show_banner("%s reaches rank %d" % [skills.Data.find(id)["name"], r])
		sound.play("level_up"))
	inv.changed.connect(func(): hero_hp = mini(hero_hp, max_hp()); hero_mp = mini(hero_mp, max_mp()))
	hero_hp = max_hp()
	hero_mp = max_mp()
	build_ui()
	if migrated:
		show_banner("Your talent points are back: abilities are taught by your trainer now")
	load_map("saltmere", "S")
	if get_tree().get_script() == null:   # test scripts run the game without the start screen
		logbook = Logbook.new(self)
		add_child(logbook)
		show_start_screen()
	else:
		behind_start = false


# The start screen (start_screen.gd): the tree is paused and the world's people and
# the HUD hidden behind it until a class is chosen. Returns the screen.
func show_start_screen() -> Control:
	behind_start = true
	var hidden: Array = [overlay, fx_layer]
	for list in [npcs, monsters]:
		for n: Dictionary in list:
			if not (list == npcs and NPC_TYPES[n["kind"]].get("wild", false)):   # T58: the wood's animals stay
				hidden.append(n["spr"])
	hidden.append(hero)
	for c in get_children():
		if c is CanvasLayer and c.layer == 10:
			hidden.append(c)
	var shadows: Array = []
	for pair in actor_shadows:
		if hidden.has(pair[0]):
			shadows.append(pair[1])
	hidden.append_array(shadows)
	var was := []
	for n in hidden:
		was.append(n.visible)
		n.visible = false
	get_tree().paused = true
	if map_def.has("start_view"):   # the tree is paused, so _process won't place the camera or the light
		camera.position = grid_to_screen(Vector2(map_def["start_view"]))
		camera.force_update_scroll()
		painter.update_lights()
	var layer := CanvasLayer.new()
	layer.layer = 30
	layer.process_mode = Node.PROCESS_MODE_ALWAYS
	add_child(layer)
	var screen: Control = preload("res://start_screen.gd").new(self)
	layer.add_child(screen)
	screen.done.connect(func(_id):
		for i in hidden.size():
			if is_instance_valid(hidden[i]):
				hidden[i].visible = was[i]
		hero.visible = true
		get_tree().paused = false
		layer.queue_free()
		resume_position())
	screen.new_hero.connect(func():
		get_tree().paused = false
		if get_tree().current_scene != null:   # tests add the game by hand
			get_tree().reload_current_scene())
	return screen


func make_label(pos: Vector2, size: int) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_outline_color", Color.BLACK)
	l.add_theme_constant_override("outline_size", 6)
	return l


func build_ui() -> void:
	add_child(edges)
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	title_label = make_label(Vector2(520, 4), 16)
	title_label.modulate.a = 0.6
	layer.add_child(title_label)
	edges.hold(title_label, Edges.TOP)
	hud = Hud.new()
	layer.add_child(hud)
	hud.setup(self)
	ability_buttons = hud.ability_buttons

	banner = make_label(Vector2(0, 150), 40)
	banner.position.x = 40
	banner.size = Vector2(1200, 60)
	banner.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART   # T170: a long line breaks in two
	banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	layer.add_child(banner)
	edges.hold(banner, Edges.TOP)

	minimap = Minimap.new()
	minimap.game = self
	minimap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	minimap.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	edges.corner(layer, Edges.TR).add_child(minimap)
	map_view = Minimap.new()
	map_view.game = self
	map_view.full = true
	map_view.visible = false
	map_view.mouse_filter = Control.MOUSE_FILTER_STOP
	map_view.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	layer.add_child(map_view)
	edges.changed.connect(func() -> void:
		if map_view.visible:
			map_view.configure()
			map_view.queue_redraw())

	bag_ui = InventoryUI.new()
	bag_ui.visible = false
	layer.add_child(bag_ui)
	bag_ui.setup(inv, hero_numbers)
	talent_ui = TalentUI.new()
	talent_ui.visible = false
	layer.add_child(talent_ui)
	talent_ui.setup(talents, inv)
	shop_ui = ShopUI.new()
	shop_ui.visible = false
	layer.add_child(shop_ui)
	shop_ui.setup(inv)
	shop_ui.sound = sound
	train_ui = TrainUI.new()
	train_ui.visible = false
	layer.add_child(train_ui)
	train_ui.setup(skills, inv)
	train_ui.sound = sound
	if DEV_MENU:
		dev_menu = DevMenu.new()
		dev_menu.visible = false
		layer.add_child(dev_menu)
		dev_menu.setup(self)
		var dev_button := Button.new()
		dev_button.text = "Dev"
		dev_button.position = Vector2(1150, 8)
		dev_button.size = Vector2(120, 64)
		dev_button.add_theme_font_size_override("font_size", 24)
		dev_button.focus_mode = Control.FOCUS_NONE
		dev_button.pressed.connect(dev_menu.toggle)
		layer.add_child(dev_button)
		edges.hold(dev_button, Edges.TR)
		fps_label = FpsLabel.new()
		layer.add_child(fps_label)
		edges.hold(fps_label, Edges.TR)
		voice_note = VoiceNote.new(self)
		layer.add_child(voice_note)
		edges.hold(voice_note, Edges.TR)
	chat_ui = ChatUI.new()
	layer.add_child(chat_ui)
	layer.move_child(chat_ui, 0)   # under the buttons and panels
	edges.hold(chat_ui.box, Edges.BL)
	quest_ui = QuestUI.new()
	quest_ui.visible = false
	layer.add_child(quest_ui)
	quest_ui.setup(quests)
	quest_ui.complete_requested.connect(func() -> void:
		complete_quest(quest_ui.chain)
		quest_ui.refresh())
	party_ui = PartyUI.new()
	party_ui.visible = false
	layer.add_child(party_ui)
	party_ui.setup(self)

	boat = Boat.new()
	boat.setup(self, layer)
	var ui_theme: Theme = preload("res://ui_theme.gd").build()   # stone and gold; a Control only inherits from a Control parent, so each panel gets it
	hud.wake_button.theme = ui_theme     # T204
	for p: Control in [bag_ui, talent_ui, shop_ui, train_ui, quest_ui, party_ui, chat_ui, dev_menu, boat]:
		if p != null:
			p.theme = ui_theme
			if p != chat_ui:
				edges.hold(p, Edges.MID)
	bag_ui.drop_requested.connect(func(id: String) -> void:
		ground_items.append({"tile": player, "id": id, "gold": 0, "age": 0.0})
		last_pickup_tile = player)


# T182: every panel calls this as it opens, so none lies on another.
func close_panels() -> void:
	bag_ui.visible = false
	talent_ui.close()
	map_view.visible = false
	shop_ui.visible = false
	train_ui.close()
	quest_ui.close()
	party_ui.close()
	boat.close()
	hud.salt_panel.visible = false
	hud.light_panel.visible = false
	hud.tip.dismiss()


func toggle_talents() -> void:
	var was: bool = talent_ui.visible
	close_panels()
	if not was:
		talent_ui.open()


func toggle_map() -> void:
	var was: bool = map_view.visible
	close_panels()
	if not was:
		map_view.visible = true
		map_view.configure()
		map_view.queue_redraw()


func toggle_bag() -> void:
	var was: bool = bag_ui.visible
	close_panels()
	if not was:
		bag_ui.visible = true
		bag_ui.refresh()


# He turns to the figure he stands beside, and they give him their greeting, if they have one.
func greet(n: Dictionary) -> void:
	face_to(n)
	n["greet"] = folk.beckons(n)
	n["anim_t"] = 0.0


func face_to(n: Dictionary) -> void:
	var d: Vector2i = n["pos"] - player
	facing = dir_name(Vector2i(signi(d.x), signi(d.y)))


# At a trainer: the Training panel (train_ui.gd) for his class's hero; another class hears one line (T121).
func open_trainer(n: Dictionary) -> void:
	greet(n)
	var teaches: String = NPC_TYPES[n["kind"]]["train"]
	if teaches != inv.hero_class:
		show_banner("%s: \"%s\"" % [n["name"], skills.Data.REFUSE[teaches]], true)
		return
	close_panels()
	train_ui.open(n["name"])


# Talking to the quest-giver: opens the conversation window (quest_ui.gd).
func talk_to_giver(n: Dictionary) -> void:
	greet(n)
	close_panels()
	quest_ui.open(NPC_TYPES[n["kind"]]["quest"])


# Pays out the finished current quest of a chain (called by the window's Complete button).
func complete_quest(chain: String) -> void:
	var i: int = quests.current(chain)
	if i < 0 or not quests.started(chain) or not quests.is_complete(chain, i):
		return
	var q: Dictionary = quests.list(chain)[i]
	# T170: no room for the reward (a bounty's pelts may free their own slot): the quest stays open
	if q.has("item") and not inv.has_room(q["item"]) and not (q["kind"] == "bring" and inv.count_of(q["target"]) <= int(q["n"])):
		show_banner("Your bag is full", true)
		return
	quests.pay_out(chain)
	if q["kind"] == "bring":
		inv.take(q["target"], int(q["n"]))
	inv.gold += int(q["gold"])
	var msg := "%s: %s (+%d gold" % [quests.giver(chain), q["done_text"], int(q["gold"])]
	if q.has("item"):
		inv.add(q["item"])
		msg += ", " + Items.ITEMS[q["item"]]["name"]
	inv.save()
	if inv.add_xp(int(q["xp"])) > 0:
		hero_hp = max_hp()
		hero_mp = max_mp()
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -120), "LEVEL UP", Color(1.0, 0.85, 0.2))
		sound.play("level_up")
	show_banner(msg + ")")


# Reports a quest event (kill / reach / boss) and announces finished quests.
func quest_event(kind: String, target: String) -> void:
	for done in quests.note(kind, target):
		show_banner("Quest complete: %s - return to %s" % [done["title"], done["giver"]])


func open_shop(n: Dictionary) -> void:
	greet(n)
	close_panels()
	shop_ui.open(n["name"])


func stats_text() -> String:
	var d: Vector2i = inv.bonus_dmg()
	return "Level %d (XP %d/%d)    HP %d / %d    Damage %d-%d    Regen %.1f/s" % [
		inv.level, inv.xp, Inventory.xp_to_next(inv.level), hero_hp, max_hp(),
		HERO_DMG_MIN + d.x + (inv.level_dmg() + talents.bonus_dmg()), HERO_DMG_MAX + d.y + (inv.level_dmg() + talents.bonus_dmg()), inv.bonus_regen() + talents.bonus_regen()]


# The equipment window's row of numbers: what each is called and what it is now.
func hero_numbers() -> Array:
	var d: Vector2i = inv.bonus_dmg()
	var more: int = inv.level_dmg() + talents.bonus_dmg()
	return [["Health", "%d / %d" % [hero_hp, max_hp()]], ["Mana", "%d / %d" % [int(hero_mp), max_mp()]],
		["Damage", "%d - %d" % [HERO_DMG_MIN + d.x + more, HERO_DMG_MAX + d.y + more]],
		["Healing", "%.1f / s" % (inv.bonus_regen() + talents.bonus_regen())]]


func class_data() -> Dictionary:
	var c: Dictionary = Classes.find(inv.hero_class)
	return c if not c.is_empty() else Classes.find("sellsword")


func max_mp() -> int:
	var c := class_data()
	return int(c["mp"]) + int(c["mp_per_level"]) * (inv.level - 1) + int(talents.total("mp"))


func mp_regen() -> float:
	return MP_REGEN_BASE + MP_REGEN_PCT * max_mp() + talents.total("mp_regen")


func max_hp() -> int:
	return int(class_data()["hp"]) + inv.bonus_hp() + int(class_data().get("hp_per_level", 10)) * (inv.level - 1) + talents.bonus_hp()   # T123: HP a level by class


# The dev menu's edited copies of a map's "lights" and "fires" (T35); not saved.
var dev_overrides := {}


func map_fire_defs() -> Array:
	if dev_overrides.has(map_id):
		return dev_overrides[map_id]["fires"]
	return map_def.get("fires", [])


const CANDLE := Color(1.0, 0.68, 0.38)      # a map light's own colour, where data/maps.gd gives none


func rebuild_map_lights() -> void:
	map_lights.clear()
	var defs: Array = dev_overrides[map_id]["lights"] if dev_overrides.has(map_id) else map_def.get("lights", [])
	for ml: Dictionary in defs:
		map_lights.append({"pos": grid_to_screen(Vector2(ml["tile"])) + Vector2(0, -float(ml["lift"])), "radius": ml["radius"],
			"strength": ml["strength"], "phase": float(map_lights.size()) * 2.1, "colour": ml.get("colour", crystals.look.get("light", CANDLE)), "night": ml.get("night", false)})


func load_map(id: String, at) -> void:
	strikes_due.clear()   # T141: a power move's later strikes stay behind
	blows_due.clear()
	fx.clear_trail()      # T160
	stop_step()           # T169: a salt read on the run
	let_go()              # whoever he was sent to stays behind
	var kept: Array = crew.keep()   # T139b: the Captain and the sailors that stood follow through a stair or a portal
	party.leave()
	world.load_map(id, at)
	load_turns()
	crew.follow(kept)
	party.arrive()        # T201
	light.snap()          # T211: a new place is a cut, not a change


# Maps a sprite's local space onto the ground: a pixel h px above the sprite's
# origin lands h * sun further along the ground. The sun (data/props.gd) shines
# from the viewer's upper left, so shadows fall to the right and away: a thing's
# shadow starts behind its own feet and shows beside it.
func shadow_xform(spr: Sprite2D) -> Transform2D:
	var sc := spr.scale
	return Transform2D(Vector2(sc.x, 0), Vector2(-sun.x, -sun.y) * sc.y, spr.position + Vector2(0, float(spr.get_meta("lift", 0.0))))


func shade_colour(a := 1.0) -> Color:
	return Color(shadow_tint.r, shadow_tint.g, shadow_tint.b, SHADE * a)


func make_shadow(spr: Sprite2D) -> Sprite2D:
	var sh := Sprite2D.new()
	sh.texture = spr.texture
	sh.centered = spr.centered
	sh.region_enabled = spr.region_enabled
	sh.region_rect = spr.region_rect
	sh.offset = spr.offset
	sh.flip_h = spr.flip_h
	sh.modulate = shade_colour()
	sh.transform = shadow_xform(spr)
	shadow_root.add_child(sh)
	return sh


# A hand-drawn prop's shadow (trees, lampposts...): its silhouette laid over on
# the ground. Only the part above the ground point casts, so nothing pokes out
# on the sunny side. Freed with the map (or its sector: world.gd keeps the one returned).
func add_shadow(spr: Sprite2D) -> Sprite2D:
	if sun == Vector2.ZERO:
		return null
	var sh := make_shadow(spr)
	var tex := spr.texture
	var top := spr.offset.y - tex.get_height() * 0.5       # local y of the image's top edge
	sh.centered = false
	sh.offset = Vector2(spr.offset.x - tex.get_width() * 0.5, top)
	sh.region_enabled = true
	sh.region_rect = Rect2(0, 0, tex.get_width(), clampf(-top, 1.0, tex.get_height()))
	wall_nodes.append(sh)
	return sh


# A moving sprite's shadow (hero, NPCs, monsters), copied from it every frame.
func add_actor_shadow(spr: Sprite2D) -> void:
	actor_shadows.append([spr, make_shadow(spr)])


func sync_actor_shadows() -> void:
	if sun == Vector2.ZERO:
		return
	var hc := grid_to_screen(draw_grid) + Vector2(0, GROUND_DROP)
	var i := 0
	while i < actor_shadows.size():
		var spr = actor_shadows[i][0]
		var sh: Sprite2D = actor_shadows[i][1]
		if not is_instance_valid(spr) or spr.is_queued_for_deletion():
			sh.queue_free()
			actor_shadows.remove_at(i)
			continue
		# T60b: beyond AI_SLEEP (tiles, Chebyshev, read off the screen offset) the actor sleeps and so does its shadow
		var d: Vector2 = (spr as Sprite2D).position - hc
		if (absf(d.x) / (TILE_W * 0.5) + absf(d.y) / (TILE_H * 0.5)) * 0.5 > AI_SLEEP:
			i += 1
			continue
		sh.visible = spr.visible
		sh.texture = spr.texture
		sh.centered = spr.centered
		sh.region_enabled = spr.region_enabled
		sh.region_rect = spr.region_rect
		sh.offset = spr.offset
		sh.flip_h = spr.flip_h
		sh.modulate = shade_colour(spr.modulate.a)
		sh.transform = shadow_xform(spr)
		i += 1


# ---------------------------------------------------------------- what the map code calls (world.gd, landmarks.gd, the tests)

func spawn_monster(type_id: String, p: Vector2i, summoned := false, appear := false, force_elite := false, elite_chance := -1.0) -> Dictionary:
	return mobs.spawn_monster(type_id, p, summoned, appear, force_elite, elite_chance)


func recall_monster(m: Dictionary, tile: Vector2i) -> void:
	mobs.recall_monster(m, tile)


func remember_floor() -> void:
	mobs.remember_floor()


func floor_clock() -> float:
	return mobs.floor_clock()


func spawn_npc(kind: String, p: Vector2i, rng: RandomNumberGenerator) -> void:
	folk.spawn_npc(kind, p, rng)


func spawn_group(kind: String, t: Vector2i) -> void:
	folk.spawn_group(kind, t)


func spawn_wildlife() -> void:
	folk.spawn_wildlife()


# ---------------------------------------------------------------- input

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_Q:
			drink_potion()
			return
		if event.keycode == KEY_E:
			drink_tonic()
			return
		if event.keycode == KEY_I or event.keycode == KEY_B:
			toggle_bag()
			return
		if event.keycode == KEY_T:
			toggle_talents()
			return
		if event.keycode == KEY_M:
			minimap.visible = not minimap.visible
			return
		if event.keycode == KEY_ESCAPE:
			close_panels()
			return
	if event is InputEventMouseButton and event.pressed and not hero_dead:
		tap_world(get_global_mouse_position())


# A tap at the world point `p`: a townsperson, a monster, a door or the ground.
func tap_world(p: Vector2) -> void:
	attack_target = null
	let_go()    # T182: a tap lets go of everyone tapped before
	ferry_with = folk.npc_at(p, "ferry")
	if ferry_with != null:
		target = ferry_with["pos"]
		return
	trade_with = folk.npc_at(p, "shop")
	if trade_with != null:
		target = trade_with["pos"]
		return
	train_with = folk.npc_at(p, "train")
	if train_with != null:
		target = train_with["pos"]
		return
	quest_with = folk.npc_at(p, "quest")
	if quest_with != null:
		target = quest_with["pos"]
		return
	party_with = folk.npc_at(p, "party")
	if party_with != null:
		target = party_with["pos"]
		return
	chat_with = folk.npc_at(p)
	if chat_with != null:
		if cheb(chat_with["pos"] - player) > Chatter.TALK_RANGE:
			target = chat_with["pos"]
		return
	var best := INF
	for m: Dictionary in monsters:
		if not m["alive"]:
			continue
		var sc := float(MonsterTypes.TYPES[m["type"]].get("tap", m["scale"]))
		var c := grid_to_screen(m["draw"]) + Vector2(0, -40 * sc)
		var d := c.distance_to(p)
		if d < 55.0 * sc and d < best:
			best = d
			attack_target = m
	if attack_target != null:
		var tm: Dictionary = attack_target
		target = tm["pos"]
	else:
		var t := portal_at(p)
		if t.x < 0:
			t = screen_to_grid(p)
		target = world.inside(t)     # T175: a tap past the edge walks him to the nearest tile inside it


func drink_potion() -> void:
	if hero_dead or inv.potions <= 0 or potion_cd > 0.0 or hero_hp >= max_hp():
		return
	inv.use_potion()
	potion_cd = POTION_COOLDOWN
	var healed := mini(roundi(POTION_HEAL * skills.heal_factor()), max_hp() - hero_hp)   # Brine Blood
	hero_hp += healed
	add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -120), "+%d" % healed, Color(0.4, 1.0, 0.4))


func drink_tonic() -> void:
	if hero_dead or inv.tonics <= 0 or potion_cd > 0.0 or hero_mp >= max_mp():
		return
	inv.use_tonic()
	potion_cd = POTION_COOLDOWN
	var gained := mini(TONIC_RESTORE, max_mp() - hero_mp)
	hero_mp += gained
	add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -120), "+%d MP" % gained, Color(0.45, 0.65, 1.0))


# ---------------------------------------------------------------- hero

func start_step(step: Vector2i) -> void:
	last_pickup_tile = Vector2i(-1, -1)
	facing = dir_name(step)
	player += step
	moving = true
	var secs := STEP_TIME * Vector2(step).length()
	step_tw = create_tween()
	step_tw.tween_property(self, "draw_grid", Vector2(player), secs)
	step_tw.finished.connect(func() -> void:
		moving = false
		step_over = clampf(step_tw.get_total_elapsed_time() - secs, 0.0, STEP_TIME * 0.5))   # (a frozen frame makes him no debt to run off)
	if step_over > 0.0:
		step_tw.custom_step(step_over)


# T158, T169: ends the step (or slide) under way: its tween would draw him on toward a tile he is no longer bound for.
func stop_step() -> void:
	for tw: Tween in [step_tw, slide_tw]:
		if tw != null and tw.is_valid():
			tw.kill()
	step_tw = null
	slide_tw = null
	moving = false
	step_over = 0.0


# T169: he stops on this tile without having chosen it (a kill, a blink, a visit, a way blocked): a door here stays shut
# to him until he taps it or steps off and on again (`target` set to it).
func stand_here() -> void:
	target = player
	door_shut = player


# T152: the hero stops where he stands: the step's tween killed (else it draws him on toward the step's end tile),
# no walk, strike, visit or talk carried on. The Captain's pool calls it once the hero has risen (crew.jump).
func halt_hero() -> void:
	stop_step()
	stand_here()
	attack_target = null
	attacking = false
	let_go()


# He is on his way to nobody.
func let_go() -> void:
	trade_with = null
	train_with = null
	ferry_with = null
	quest_with = null
	party_with = null
	chat_with = null


# T168: nothing marks a way in or out but what is built there, save a dungeon's stairs and the exit a dead boss opens.
func portal_marked(p: Dictionary) -> bool:
	return p.get("stair", false) or p.get("needs_clear", false)


# T168: the portal whose door the tap at `at` is on, else (-1, -1). A door or cave mouth stands on the up-screen edge of
# its tile, with a building or rock behind it; a room's doorway is a low gap with floor behind it, so its box is small.
func portal_at(at: Vector2) -> Vector2i:
	for p: Dictionary in portals:
		if portal_marked(p):
			continue
		var t: Vector2i = p["tile"]
		var foot := grid_to_screen(Vector2(t)) + Vector2(TILE_W * 0.25, -TILE_H * 0.25)
		var box := Rect2(foot + Vector2(-TILE_W * 0.5, -world.DOOR_H), Vector2(TILE_W, world.DOOR_H + TILE_H * 0.25))
		if not is_solid(t + Vector2i(0, -1)):
			box = Rect2(foot + Vector2(-TILE_W * 0.25, -TILE_H * 0.5), Vector2(TILE_W * 0.5, TILE_H * 0.75))
		if box.has_point(at) or (p.has("over") and on_structure(p["over"], at)):
			return t
	return Vector2i(-1, -1)


# T182: whether the world point `at` is on the picture of the structure standing on the tiles `rect`.
func on_structure(rect: Rect2i, at: Vector2) -> bool:
	for b: Dictionary in buildings:
		if b["rect"] == rect:
			for s: Sprite2D in b["slices"]:
				if Rect2(s.position + s.offset * s.scale, s.region_rect.size * s.scale).has_point(at):
					return true
	return false


func check_portal() -> void:
	if door_shut == player:   # T169
		return
	for p: Dictionary in portals:
		if p["tile"] == player and (cleared or not p.get("needs_clear", false)):
			sound.play("door")
			outside.enter(p)     # T128
			return


# T129c: the yard's gate turns him back: whatever he was walking to beyond it is dropped.
func halt_hero_at_gate() -> void:
	attack_target = null
	attacking = false
	let_go()


func decide_hero_action() -> void:
	guard_yard.turn_back()
	guard_yard.bar(true)
	_hero_action()
	guard_yard.bar(false)


func _hero_action() -> void:
	if attack_target != null:
		var m: Dictionary = attack_target
		if not m["alive"]:
			attack_target = null
			stand_here()
			return
		var d: Vector2i = m["pos"] - player
		if cheb(d) <= 1:
			if spin_from != "":   # T157: a spin cast on the way in turns all seven frames before the swing
				return
			facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
			attacking = true
			sound.play("swing")
			attack_hit_done = false
			anim_time = 0.0
			return
		target = m["pos"]
	else:
		var sent = trade_with if trade_with != null else train_with if train_with != null else ferry_with if ferry_with != null else quest_with if quest_with != null else party_with
		if sent != null:
			var there := cheb(sent["pos"] - player) <= int(NPC_TYPES[sent["kind"]].get("reach", TRADE_RANGE))
			if not there:
				target = sent["pos"]
			if there or no_way(target):
				let_go()
				stand_here()
				if there:
					call_on(sent)
				return
	pick_up_at(player, false)   # gold is picked up just by walking over it
	if player == target:
		if last_pickup_tile != player:
			last_pickup_tile = player
			pick_up_at(player, true)
		check_portal()
		return
	var path := path_to(player, target)
	var past: Vector2i = crew.way_through(target, path)   # T182: only his own crew in the way: they change places
	if past != player:
		crew.give_way(past)
		start_step(past - player)
	elif path.size() >= 2 and tile_free(path[1]):
		start_step(path[1] - player)
	elif path.size() < 2 and attack_target == null:
		target = player   # as near as he can get to what was tapped: a stair's arch is rock, its tile the nearest to it
	else:
		stand_here()


# Nobody can get to `to` from here, nor by changing places with one of his own crew.
func no_way(to: Vector2i) -> bool:
	var route := path_to(player, to)
	return (route.size() < 2 or not tile_free(route[1])) and crew.way_through(to, route) == player


# Beside the one he was sent to: what a tap on them does (NPC_TYPES).
func call_on(n: Dictionary) -> void:
	if folk.is_for(n, "shop"):
		open_shop(n)
	elif folk.is_for(n, "train"):
		open_trainer(n)
	elif folk.is_for(n, "ferry"):
		face_to(n)
		boat.open(n)
	elif folk.is_for(n, "party"):
		greet(n)
		close_panels()
		party_ui.open(n["name"])
	else:
		talk_to_giver(n)


func hero_hit_monster() -> void:
	if attack_target == null:
		return
	var m: Dictionary = attack_target
	if not m["alive"]:
		return
	crew.leap_at(m)   # T148: the nearby sailors leap beside the foe
	var r := hero_roll(float(class_data()["dmg_mult"]))
	if skills.knows("heavy_hand"):   # T121: a mana a Strike; every 4th lands for double and stokes a power stack
		var hh: Dictionary = skills.Data.find("heavy_hand")
		hero_mp = mini(max_mp(), hero_mp + int(hh["mana"]))
		abilities.strikes += 1
		if abilities.strikes % int(hh["every"]) == 0:
			r[0] = roundi(int(r[0]) * float(hh["mult"]))
			abilities.add_power(int(class_data()["power_max"]))
	if int(r[0]) > 0:
		sound.play("hit")
	feedback.flash(m["spr"], Color(1.8, 1.8, 1.8), mobs.monster_tint(m))
	hold_blow()
	mobs.give_way(m, draw_grid, 1.3 if r[1] else 1.0)
	var dealt := mobs.hurt_monster(m, r[0], r[1])
	stones.on_hit("strike", m, dealt)   # T124: the Strike's stone; Den Mother's Fang leeches
	stones.leech(dealt * float(Items.ITEMS.get(inv.worn("weapon"), {}).get("leech", 0.0)))


# His clip holds still on a blow (update_hero makes the time up again).
func hold_blow() -> void:
	if anim == "Attack" and hold_t <= 0.0:
		hold_t = BLOW_HOLD


# Damage roll for a hit worth `mult` of a normal one; returns [dmg, crit]. A spell (an ability's hit) adds
# Flame Script's crit (T121); `more_crit` is a power move's own (T141: Cleave's strikes).
func hero_roll(mult: float, spell := false, more_crit := 0.0) -> Array:
	var bd: Vector2i = inv.bonus_dmg()
	var dmg := randi_range(HERO_DMG_MIN + bd.x + (inv.level_dmg() + talents.bonus_dmg()), HERO_DMG_MAX + bd.y + (inv.level_dmg() + talents.bonus_dmg()))
	dmg = maxi(1, roundi(dmg * mult))
	var cc: float = talents.crit_chance()
	if spell and skills.knows("flame_script"):
		cc += float(skills.Data.find("flame_script")["crit"])
	if spell:
		cc += talents.spell_crit()   # Spark Eye (T123)
	cc += more_crit
	var crit := randf() < cc
	if crit:
		dmg *= 2
	return [dmg, crit]


# The monster a spell strikes, for the crew to leap at (T170: tapped or not): the tapped one if it is among the hits,
# else the first; a spell on himself leaves the tapped one.
func spell_foe(hits: Array) -> Dictionary:
	var first := {}
	for h: Dictionary in hits:
		if h.get("m") is Dictionary:
			if is_same(h["m"], attack_target):
				return h["m"]
			if first.is_empty():
				first = h["m"]
	if first.is_empty() and attack_target != null:
		return attack_target
	return first


func use_ability(id: String) -> bool:
	if hero_dead:
		return false
	if id == "bind_drowned" and crew.can_jump():   # T139: a second press within 3 s, back to his pool
		crew.jump()
		return true
	if id == "bind_drowned" and crew.up():   # T139b: while he is up the ring is his pool: no mana, its own cooldown
		return crew.come()
	var cost: int = abilities.mana_cost(id)
	if abilities.can_use(id) and hero_mp < cost:
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "Not enough mana", Color(0.45, 0.65, 1.0))
		return false
	var hits: Array = abilities.use(id, player, monsters, attack_target)
	if hits.is_empty():
		return false
	hero_mp -= cost
	crew.leap_at(spell_foe(hits))   # T148
	var rf: float = skills.factor(id)   # T121: the rank's +10% / +20% to the main number
	skills.train(id, inv.level)
	# kill power (T46): the marked ability gets +10% a stack; at the maximum it is empowered
	var is_marked: bool = id == skills.marked_id()
	var pmax: int = int(class_data()["power_max"])
	var empowered: bool = is_marked and abilities.power >= pmax
	var pf: float = abilities.power_factor(abilities.power, empowered) if is_marked else 1.0
	var stacks: int = abilities.power
	# T141: a power move with "power" in its row (Cleave's) is strikes in a blink, each with more crit, not doubled
	var pw: Dictionary = skills.Data.find(id).get("power", {}) if empowered else {}
	var struck: bool = pw.has("strikes")
	var later_foes := []
	if struck:
		pf = 1.0
	if pw.has("reach"):   # T152: Salt Charm's is still doubled, flung at every foe within reach (spin_hits)
		hits = spin_hits(hits, int(pw["reach"]))
	if empowered:
		abilities.power = 0
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -180), "%s!" % class_data()["power"], Color(1.0, 0.85, 0.2), true)
		if hud != null:
			hud.flash_ring(id)
	sound.play("cast")
	hero_cast(id, hits, bool(pw.get("spin", false)))
	fx.cast(id, hits, stacks, is_marked, empowered)
	stones.on_cast(id, empowered)   # T124: a Hagstone's barrier
	if id == "iron_skin":
		abilities.skin_t *= pf * rf
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "Iron Skin", Color(0.7, 0.8, 0.95))
		if talents.unbroken():
			var heal := int(max_hp() * float(talents.Data.find("unbroken")["heal"]) * pf)
			hero_hp = mini(max_hp(), hero_hp + heal)
			add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -160), "+%d" % heal, Color(0.4, 1.0, 0.4))
		if talents.iron_call():   # T123: every foe within 3 turns on the hero and steps in
			var ic: Dictionary = talents.Data.find("iron_call")
			for o: Dictionary in monsters:
				if o["alive"] and not o["dummy"] and cheb(o["pos"] - player) <= int(ic["range"]):
					o["engaged"] = true
					o["taunt_t"] = 0.0
					o["called_t"] = float(crew.spec()["taunt_time"])      # T202: he shouted, so him before anyone nearer
			add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -180), "Iron Call", Color(0.85, 0.8, 0.7), true)
		return true
	if id == "ash_ward":
		abilities.ward_t *= pf * rf
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "Ash Ward", Color(0.8, 0.6, 0.4))
		return true
	if id == "brine_mend":
		abilities.mend_t *= pf
		mend_left = max_hp() * talents.mend_heal() * pf * rf * skills.heal_factor()
		mend_rate = mend_left / abilities.mend_t
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "Brine Mend", Color(0.6, 0.9, 0.8))
		return true
	if id == "bind_drowned":
		crew.call_captain(empowered)
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "The Drowned Captain", Color(0.6, 0.95, 0.8))
		return true
	if id == "cinder_step":
		var sd: Dictionary = skills.Data.find("cinder_step")
		var left: Vector2i = player
		smoulders.append({"tile": left, "t": float(sd["smoulder"]), "acc": 0.0, "dot": float(sd["dot"])})
		step_to(hits[0]["to"])
		if talents.cinder_veil():   # T123: it leaves Ash Ward up for 4 s
			abilities.ward_t = maxf(abilities.ward_t, float(talents.Data.find("cinder_veil")["ward"]))
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "Cinder Step", Color(0.9, 0.6, 0.3))
		return true
	if id == "bitter_mark":
		var bm: Dictionary = skills.Data.find("bitter_mark")
		var bt: Dictionary = hits[0]["m"]
		bt["mark_t"] = float(bm["duration"]) * pf
		bt["salt_t"] = bt["mark_t"] * skills.dot_factor()   # T181: Lingering Salt lengthens the salt, not the +20%
		bt["mark_more"] = talents.mark_more() * rf   # Bitterness (T123)
		var br := hero_roll(float(bm["dot"]) * rf, true)
		bt["mark_dps"] = float(br[0]) * (0.5 if br[1] else 1.0)
		bt["mark_acc"] = 0.0
		bt["mark_by"] = ""
		bt["engaged"] = true
		mobs.give_way(bt, draw_grid, 0.6)
		add_floater(grid_to_screen(Vector2(bt["pos"])) + Vector2(0, -120), "Marked", Color(0.5, 0.8, 1.0), true)
		return true
	if id == "shoulder_rush":
		rush_to(hits[0]["m"])
	# each blow lands when its effect reaches the foe (fx.arrivals set its "at")
	var cast := {"id": id, "cost": cost, "refunded": false, "blade": cast_clip == "Attack", "heard": false,
		"stone": Stones.Data.POWER if empowered and not struck else 1.0}
	for h: Dictionary in hits:
		var m: Dictionary = h["m"]
		var far := 1.0
		if skills.knows("far_burning"):   # T121: +2% a tile between the hero and the foe hit
			var fb: Dictionary = skills.Data.find("far_burning")
			far += minf(float(fb["cap"]), float(fb["per_tile"]) * cheb(m["pos"] - player))
		if struck:
			later_foes.append([m, h["mult"] * rf * far])
		blows_due.append({"t": float(h.get("at", 0.0)), "cast": cast, "m": m, "mult": h["mult"] * pf * rf * far,
			"crit": float(pw.get("crit", 0.0)), "main": h.get("main", false)})
	if id == "shoulder_rush" and talents.relentless():   # Relentless: the rush readies Sunder
		abilities.cd["sunder"] = 0.0
	if id == "flashfire" and talents.burning_ground():
		burn_ground()
	if struck and int(pw["strikes"]) > 1:
		strikes_due.append({"id": id, "t": float(pw["gap"]), "gap": float(pw["gap"]), "left": int(pw["strikes"]) - 1,
			"crit": float(pw["crit"]), "foes": later_foes})
	return true


# The abilities' blows on their way land as their time comes; dropped if the hero dies. Tests that ask what a cast did
# call land_blows() to have them all at once.
func tick_blows(delta: float) -> void:
	if hero_dead:
		blows_due.clear()
	if blows_due.is_empty():
		return
	var now := []
	var still := []
	for b: Dictionary in blows_due:
		b["t"] -= delta
		(now if float(b["t"]) <= 0.0 else still).append(b)
	blows_due = still
	for b: Dictionary in now:
		land_blow(b)


func land_blows() -> void:
	tick_blows(1000.0)


func land_blow(b: Dictionary) -> void:
	var cast: Dictionary = b["cast"]
	var id: String = cast["id"]
	var m: Dictionary = b["m"]
	if not m["alive"] or not is_instance_valid(m["spr"]):   # another blow was quicker, or its sector was put aside
		return
	if id == "shoulder_rush":
		m["stun_t"] = talents.rush_stun()   # Long Charge (T123)
	var r := hero_roll(float(b["mult"]), true, float(b["crit"]))
	if r[1] and not cast["refunded"] and skills.knows("flame_script"):   # a spell crit pays half its mana back
		cast["refunded"] = true
		hero_mp = mini(max_mp(), hero_mp + ceili(int(cast["cost"]) * float(skills.Data.find("flame_script")["refund"])))
	var fire := id in ["firebolt", "flashfire"]
	if cast["blade"] and not cast["heard"]:   # struck by hand, not flung: he feels it and it is heard, once a swing
		cast["heard"] = true
		hold_blow()
		sound.play("hit")
	feedback.flash(m["spr"], Color(1.6, 0.8, 0.3) if fire else Color(1.8, 1.8, 1.8), mobs.monster_tint(m))
	mobs.give_way(m, draw_grid, 1.4 if r[1] or id in ["sunder", "shoulder_rush"] else 1.0)
	var dealt := mobs.hurt_monster(m, r[0], r[1], Color(1.0, 0.6, 0.2) if fire else Color(1.0, 1.0, 1.0), true)
	stones.on_hit(id, m, dealt, float(cast["stone"]))   # T124: the ring's stones ride every hit
	if id == "salt_charm" and talents.marsh_rot() and m["alive"]:
		var rd: Dictionary = talents.Data.find("marsh_rot")
		mobs.add_dot(m, "rot", r[0] * float(rd["rot"]), float(rd["rot_time"]))
	if id == "cleave" and talents.deep_cut() and m["alive"]:   # T123: the riders on a hit
		var dc: Dictionary = talents.Data.find("deep_cut")
		mobs.add_dot(m, "bleed", r[0] * float(dc["dot"]), float(dc["time"]))
	if id == "firebolt" and b["main"] and talents.searing_mark() and m["alive"]:
		var sm: Dictionary = talents.Data.find("searing_mark")
		mobs.add_dot(m, "burn", r[0] * float(sm["dot"]), float(sm["time"]))
	if id == "flashfire" and talents.backdraft() and m["alive"]:
		mobs.throw_back(m)
	if id == "sunder" and not m["alive"] and talents.relentless():   # Relentless: a Sunder kill readies the rush
		abilities.cd["shoulder_rush"] = 0.0


# T152: Salt Charm's power move: its target (hits[0]) and every other live foe within `reach` tiles of the hero
# (Chebyshev, as the charm measures; no line of sight, as Flashfire), each once at the charm's full number. Salt
# Shards' 60% beside the target is dropped, since every foe is already struck.
func spin_hits(hits: Array, reach: int) -> Array:
	var main_hit: Dictionary = hits[0]
	var out := [main_hit]
	for m: Dictionary in monsters:
		if m["alive"] and not is_same(m, main_hit["m"]) and cheb(m["pos"] - player) <= reach:
			out.append({"m": m, "mult": main_hit["mult"], "kind": main_hit["kind"]})
	return out


# T141: Cleave's power move strikes again `gap` after the cast, on the foes the first struck that
# still live: each strike its own roll with the power move's crit, its own floater, its stones once, Deep Cut's bleed.
# Owner, 2026-12-18 ("Cleave still doesn't do a second animation"): each later strike is a second swing, the hero's
# Attack clip again (not while he walks) and Cleave's whole effect again (fx.strike_again: the sweep, the runes, the
# marks, Reaper's turn and thunder). Owner, the same day: "Always swing twice, just for show": it swings even when
# the first strike killed every foe it struck (no foe left: no damage and no marks; he keeps his facing).
# One cast: mana, cooldown, training and the Fury stacks were counted by use_ability. Dropped if the hero dies.
func tick_strikes(delta: float) -> void:
	if hero_dead:
		strikes_due.clear()
		return
	for s: Dictionary in strikes_due.duplicate():
		s["t"] -= delta
		if float(s["t"]) > 0.0:
			continue
		var live := []
		for f: Array in s["foes"]:
			if f[0]["alive"]:
				live.append({"m": f[0]})
		if not moving:
			hero_cast(str(s["id"]), live)
		fx.strike_again(live)
		var cast := {"id": s["id"], "cost": 0, "refunded": true, "blade": true, "heard": false, "stone": 1.0}
		for f: Array in s["foes"]:
			if f[0]["alive"]:   # each lands as this swing's blade arrives, as the first's did
				blows_due.append({"t": BLOW_FRAME / ATTACK_FPS, "cast": cast, "m": f[0], "mult": f[1], "crit": s["crit"], "main": false})
		s["left"] -= 1
		s["t"] += float(s["gap"])
		if int(s["left"]) <= 0:
			strikes_due.erase(s)


# Burning Ground (T123): Flashfire's floor burns for 4 s, a quarter of a hit a second to foes on it (smoulders).
func burn_ground() -> void:
	var bg: Dictionary = talents.Data.find("burning_ground")
	var r: int = talents.flash_range()
	var from := grid_to_screen(draw_grid)
	for dy in range(-r, r + 1):
		for dx in range(-r, r + 1):
			var t: Vector2i = player + Vector2i(dx, dy)
			if t != player and not is_solid(t):
				smoulders.append({"tile": t, "t": float(bg["time"]), "acc": 0.0, "dot": float(bg["dot"]),
					"wait": fx.PILLAR_T + fx.wave_time(from, grid_to_screen(Vector2(t)))})   # alight once the wave has reached it
	# its floor of fire is fx.gd's (flashfire: burning_ground, T126)


# Rekindle (T123): a blow that would kill leaves 1 HP, casts Cinder Step free and gives back 30% mana.
func rekindle() -> void:
	var rk: Dictionary = talents.Data.find("rekindle")
	hero_hp = 1
	abilities.rekindle_t = float(rk["every"])
	hero_mp = mini(max_mp(), hero_mp + roundi(max_mp() * float(rk["mana"])))
	add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -170), "Rekindle", Color(1.0, 0.6, 0.25), true)
	var to: Vector2i = abilities.cinder_tile(player, monsters)
	if to == player:
		return
	var sd: Dictionary = skills.Data.find("cinder_step")
	fx.cast("cinder_step", [{"m": null, "mult": 0.0, "kind": "cinder_step", "to": to}], 0, false, false)
	smoulders.append({"tile": player, "t": float(sd["smoulder"]), "acc": 0.0, "dot": float(sd["dot"])})
	step_to(to)


# T51 Bind the Drowned: raises thralls beside the hero (one, or two with Two Bound); a new binding
# replaces the oldest when all slots are taken.
# T78: a spell plays Cast facing its target; an ability with "clip" in data/talents.gd plays that clip.
# T152: `spin` (Salt Charm's power move) turns him once on the spot, clockwise: each of the Cast clip's 7 frames shows
# in the next of his eight directions, starting 45 degrees on from the target, so he faces it again as the clip
# ends (update_hero steps `facing`; the weapon overlay plays the same frame and direction).
func hero_cast(id: String, hits: Array, spin := false) -> void:
	if hero_dead:
		return
	var h0 = hits[0] if not hits.is_empty() else null   # none: Cleave's second swing for show, his facing kept
	if h0 is Dictionary and h0.has("m") and h0["m"] is Dictionary and h0["m"].has("pos"):
		var d: Vector2i = h0["m"]["pos"] - player
		if d != Vector2i.ZERO:
			facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
	var td = skills.Data.find(id)
	cast_clip = str(td.get("clip", "Cast")) if td is Dictionary else "Cast"
	cast_t = (19.0 / ATTACK_FPS) if cast_clip == "Attack" else (7.0 / CAST_FPS)
	spin_from = facing if spin and cast_clip == "Cast" else ""
	if spin_from != "":   # T157: a spin ends a swing under way; decide_hero_action holds the next to the clip's end
		attacking = false
	anim = ""    # restart the clip even when it is already showing
	hit_t = 0.0


# The direction the spin shows now (T152): the target's, plus 45 degrees for each Cast frame shown so far, plus one.
func spin_facing() -> String:
	var k := clampi(int(anim_time * CAST_FPS), 0, 6)
	return "%03d" % (posmod(int(spin_from) + 45 * (k + 1), 360))


func clear_thralls() -> void:   # the Captain and his crew sink (crew.gd)
	crew.clear()


# Shoulder Rush: the hero slides to the free tile next to the foe over 0.15 s.
func rush_to(m: Dictionary) -> void:
	var best := player
	var bd := 999
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var t: Vector2i = m["pos"] + Vector2i(dx, dy)
			if (dx != 0 or dy != 0) and tile_free(t) and not guard_yard.keeps_out(t):
				var d := maxi(absi(t.x - player.x), absi(t.y - player.y))
				if d < bd:
					bd = d
					best = t
	if best == player:
		return
	stop_step()
	player = best
	stand_here()
	var tw := create_tween()
	slide_tw = tw
	tw.tween_property(self, "draw_grid", Vector2(player), 0.15)


# Cinder Step (T122): the hero is simply on the new tile (no walk), as a rush slides him there.
func step_to(t: Vector2i) -> void:
	halt_hero()   # T158; T170: he lets go of the foe and the swing, else he walks straight back
	player = t
	stand_here()
	var tw := create_tween()
	slide_tw = tw
	tw.tween_property(self, "draw_grid", Vector2(player), 0.12)


func rebuild_ability_row() -> void:
	if hud != null:
		hud.rebuild_skills()


func refresh_hero_look() -> void:
	var was := hero_body_set + hero_weapon_set + hero_helm_set
	hero_body_set = HeroLook.body_set(inv)
	hero_weapon_set = HeroLook.weapon_set(inv)
	hero_helm_set = HeroLook.helm_set(inv)
	if hero_body_set + hero_weapon_set + hero_helm_set != was:
		load_turns()


func hero_rest_tint() -> Color:
	return Color(0.65, 0.72, 0.85) if abilities.skin_active() else Color.WHITE


# `from`: the grid place the blow came from (hero_struck).
func damage_hero(dmg: int, col: Color, from := NOWHERE) -> void:
	if hero_dead or god_mode:
		return
	if abilities.skin_active():
		dmg = maxi(1, roundi(dmg * float(skills.Data.find("iron_skin")["taken"])))
	if abilities.mend_active() and talents.salt_circle():
		dmg = maxi(1, roundi(dmg * float(talents.Data.find("salt_circle")["taken"])))
	if skills.knows("hold_the_line"):   # T121: 5% less a foe within 1 tile, at most 25% (Hold Fast more, T123)
		var near := 0
		for o: Dictionary in monsters:
			if o["alive"] and cheb(o["pos"] - player) <= 1:
				near += 1
		if abilities.skin_active() and talents.iron_call():   # T123: each counts twice while Iron Skin lasts
			near *= int(talents.Data.find("iron_call")["count"])
		dmg = maxi(1, roundi(dmg * (1.0 - minf(talents.hold_cap(), talents.hold_per() * near))))
	dmg = stones.absorb(dmg)   # T124: Hagstone's barrier is taken first
	if dmg <= 0:
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -120), "barrier", Color(0.8, 0.78, 0.7))
		since_hit = 0.0
		return
	if abilities.ward_active() and hero_mp > 0:
		var pm: float = talents.ward_per_mana()   # Dense Ash (T123)
		var paid := mini(dmg / 2, int(hero_mp / pm))
		if paid > 0:
			hero_mp = maxi(0, hero_mp - ceili(paid * pm))
			dmg -= paid
	hero_hp -= dmg
	if hero_hp <= 0 and talents.rekindle() and abilities.rekindle_t <= 0.0:
		rekindle()
	if hero_hp > 0 and skills.knows("ashen_hide") and abilities.ashen_t <= 0.0 and not abilities.ward_active():
		var ah: Dictionary = skills.Data.find("ashen_hide")
		if hero_hp <= max_hp() * float(ah["below"]):   # T121: Ash Ward raises itself, free
			abilities.ward_t = float(skills.Data.find("ash_ward")["duration"]) * skills.factor("ash_ward")
			abilities.ashen_t = float(ah["every"])
			add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -160), "Ashen Hide", Color(0.8, 0.6, 0.4))
	cancel_salt("The salt is spilled")
	if hero_hp > 0:
		hero_struck(from)
	sound.play("hero_hurt")
	since_hit = 0.0
	add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -120), "-%d" % dmg, col)
	feedback.flash(hero, HURT_GLOW, hero_rest_tint())
	if hero_hp <= 0:
		hero_hp = 0
		hero_dead = true
		if crew.whose == "":      # (the party's Saltbinder fights on with hers)
			clear_thralls()
		run_back.hero_down()   # T204
		dead_time = 0.0
		attacking = false
		attack_target = null
		stand_here()
		anim_time = 0.0


# A blow moves him (T195) as his moves a foe (give_way): whatever he is doing his picture is pushed and tilted away from
# `from`; standing, with it before him, he plays his recoil instead of the tilt, and any tap, step or swing cuts that short.
# Only his picture: his tile, his path, his swing and the camera go on. Many foes at once must not make him shiver: a blow
# soon after another only nudges him on from where he is, and in his recoil not even that: his feet are planted.
func hero_struck(from: Vector2) -> void:
	var full := steady_t <= 0.0
	if full:
		steady_t = Crew.FLINCH_EVERY
	elif hit_t > 0.0:
		return
	if from != NOWHERE:
		var d := grid_to_screen(draw_grid) - grid_to_screen(from)
		var by := d.normalized() if d.length() > 1.0 else -mobs.ahead(facing).normalized()
		hero_give_from = give_now()
		hero_give = (hero_give_from + by * (1.0 if full else HERO_GIVE_SOFT)).limit_length(1.0)
		hero_give_t = 0.0
		hero_reels = false
		hero_lean = RUN_LEAN if anim == "Run" else GIVE_LEAN
	if full and anim == "Run":   # T199: struck as he runs his legs check for a moment, then hurry on (update_hero); his way and his pace do not
		hold_t = BLOW_HOLD
	if full and not attacking and cast_t <= 0.0 and not moving and (from == NOWHERE or mobs.faces({"draw": draw_grid, "face": facing}, from)):
		var meta = sprite_meta(hero_body_set, "Hit", facing)
		hit_t = float(meta[2]) / HIT_FPS if meta != null else 0.0
		hero_reels = true
		anim = ""


# Where the push has him now: half the way in the first frame and there in the next, held with the blow, eased back (as ease_push).
func give_now() -> Vector2:
	return hero_give_from.lerp(hero_give, minf(1.0, 0.5 + hero_give_t * 30.0)) * (1.0 - smoothstep(BLOW_HOLD, GIVE_TIME, hero_give_t))


func respawn_hero() -> void:
	hero_dead = false
	abilities.clear()
	hero_hp = max_hp()
	hero_mp = max_mp()
	salt_id = ""
	if map_id != "saltmere":   # T204: death anywhere wakes you in the salt chapel (T69: on the plaza); the run back is the price
		load_map("saltmere", "chapel")
	else:
		stop_step()
		player = markers["chapel"]
		stand_here()
		draw_grid = Vector2(player)
		moving = false
		anim_time = 0.0
		world.update_sectors(true)
	run_back.woken()


# The facing he is drawn in (owner, 2026-12-23: "put the sweep in"): running or standing he swings round to `facing`
# through the ones between, his legs keeping their stride. Only the picture: the step and the tap already go the new way,
# and a blow, a cast or a fall faces its way at once.
func turn_shown(delta: float) -> String:
	turn_t = maxf(0.0, turn_t - delta)
	if anim != "Run" and anim != "Idle":
		shown = facing
		turn_t = 0.0
	elif shown != facing and turn_t <= 0.0:
		var gap := wrapi(int(facing) - int(shown), -180, 180)
		if absi(gap) <= 45:
			shown = facing
		else:
			var way := signi(gap)
			if absi(gap) == 180:
				way = 1 if int(shown) < 180 else -1   # an about-turn goes by the viewer's side, where his face shows
			shown = "%03d" % posmod(int(shown) + 45 * way, 360)
			turn_t = TURN_TIME
	return shown


# A sheet loads the first time it shows, and a turn shows up to four in 0.1 s: his standing and running ones load with the
# map and with a change of gear, not in the middle of a turn.
func load_turns() -> void:
	for set_id: String in [hero_body_set, hero_weapon_set, hero_helm_set]:
		if set_id != "":
			for k in 8:
				get_tex(set_id, "Run", "%03d" % (k * 45))
				get_tex(set_id, "Idle", "%03d" % (k * 45))


func update_hero(delta: float) -> void:
	since_hit += delta
	abilities.tick(delta)
	if mend_left > 0.0 and not hero_dead:
		var step := minf(mend_left, mend_rate * delta)
		mend_left -= step
		mend_acc += step
		var mh := int(mend_acc)
		mend_acc -= mh
		hero_hp = mini(max_hp(), hero_hp + mh)
		if abilities.mend_t <= 0.0:
			hero_hp = mini(max_hp(), hero_hp + roundi(mend_acc))
			mend_left = 0.0
			mend_acc = 0.0
	elif hero_dead:
		mend_left = 0.0
	if not hero.has_meta("flash_tween") or not (hero.get_meta("flash_tween") as Tween).is_valid() or not (hero.get_meta("flash_tween") as Tween).is_running():
		hero.modulate = hero_rest_tint()
	potion_cd = maxf(0.0, potion_cd - delta)
	tick_salt(delta)
	var regen: float = inv.bonus_regen() + talents.bonus_regen() + (REGEN_RATE if since_hit > REGEN_DELAY else 0.0)
	if not hero_dead and hero_hp < max_hp() and regen > 0.0:
		regen_acc += regen * delta
		var whole := int(regen_acc)
		regen_acc -= whole
		hero_hp = mini(max_hp(), hero_hp + whole)
	if not hero_dead and hero_mp < max_mp():
		mp_acc += mp_regen() * delta
		var mw := int(mp_acc)
		mp_acc -= mw
		hero_mp = mini(max_mp(), hero_mp + mw)
	var anim_name := "Idle"
	if hero_dead:
		anim_name = "Death"
	elif attacking:
		anim_name = "Attack"
	elif cast_t > 0.0:
		anim_name = cast_clip
	elif moving:
		anim_name = "Run"
	elif hit_t > 0.0:
		anim_name = "Hit"
	cast_t = maxf(0.0, cast_t - delta)
	hit_t = maxf(0.0, hit_t - delta) if anim_name == "Hit" else 0.0   # cut short, it does not start again after the step
	steady_t = maxf(0.0, steady_t - delta)
	if hero_dead:
		cast_t = 0.0
		hit_t = 0.0
	if anim_name != anim:
		anim = anim_name
		anim_time = 0.0
		hold_t = BLOW_HOLD if anim == "Hit" else 0.0
		hold_owed = 0.0
	var held := minf(hold_t, delta)   # to the split second, so a slow phone's long frames hold no longer
	hold_t -= held
	hold_owed += held
	var made_up := minf(hold_owed, (delta - held) * (RUN_CATCH if anim == "Run" else CATCH_UP))
	hold_owed -= made_up
	anim_time += delta - held + made_up
	if spin_from != "":   # T152: the spin steps him round; when the clip ends he faces the target again
		if anim == "Cast":
			facing = spin_facing()
		else:
			facing = spin_from
			spin_from = ""
	var fps := IDLE_FPS
	if anim == "Run":
		fps = hero_run_fps
	elif anim == "Attack":
		fps = ATTACK_FPS
	elif anim == "Death":
		fps = DEATH_FPS
	elif anim == "Cast":
		fps = CAST_FPS
	elif anim == "Hit":
		fps = HIT_FPS
	var loop := anim == "Idle" or anim == "Run"
	var seen := turn_shown(delta)
	var prog := show_frame(hero, hero_body_set, anim, seen, anim_time, fps, loop)
	for over: Array in [[hero_helm, hero_helm_set], [hero_weapon, hero_weapon_set]]:
		if over[1] != "" and hero.visible:
			show_frame(over[0], over[1], anim, seen, anim_time, fps, loop)
		else:
			over[0].visible = false
	if anim == "Attack":
		if not attack_hit_done and int(anim_time * ATTACK_FPS) >= BLOW_FRAME:
			attack_hit_done = true
			hero_hit_monster()
		if prog >= 1.0:
			attacking = false
	var give := give_now()
	if hero_reels and anim == "Hit":   # the clip throws him back over his planted foot: pushed as well, his feet would slide (T199)
		give = hero_give_from * (1.0 - smoothstep(BLOW_HOLD, GIVE_TIME, hero_give_t))
	hero.position = grid_to_screen(draw_grid) + Vector2(0, GROUND_DROP) + give * (FLINCH_PX if hero_reels else GIVE_PX)
	hero.rotation = 0.0 if hero_reels else give.x * hero_lean
	hero_give_t += delta


# ---------------------------------------------------------------- salts (T69)

# Why the salt cannot be read here ("" if it can).
func salt_refusal(id: String) -> String:
	if hero_dead:
		return "You cannot"
	if inv.salts.get(id, 0) <= 0:
		return "None left"
	if salt_id != "":
		return "Already reading a salt"
	var kind: String = Items.ITEMS[id]["salt"]
	if kind == "day" and not map_def.has("mouth"):
		return "No dungeon mouth to return to"
	if kind == "drift" and map_id != "saltmere":
		return "Nowhere to drift underground"
	if kind == "drift" and drift_tile() == world.NO_SECTOR:
		return "No free ground far enough"
	return ""


# A tile drift_ok passes, or NO_SECTOR.
func drift_tile() -> Vector2i:
	for _try in 200:
		var t := Vector2i(randi_range(0, map_w - 1), randi_range(0, map_h - 1))
		if drift_ok(t):
			return t
	return world.NO_SECTOR


# Whether the Drifting Salt may set him on t: free, SALT_DRIFT_MIN tiles off or more, and (T169) with a way to the plaza.
func drift_ok(t: Vector2i) -> bool:
	return (t - player).length() >= SALT_DRIFT_MIN and tile_free(t) and not world.door_tiles.has(t) \
		and not guard_yard.keeps_out(t) and way_between(t, markers["S"])


# T169: whether the ground alone lets him walk from a to b (whoever stands in the way moves on). Searched from a, so a
# shut-in pocket costs only its own tiles.
func way_between(a: Vector2i, b: Vector2i) -> bool:
	return not is_solid(a) and not is_solid(b) and not astar.get_id_path(a, b).is_empty()


# Starts reading a salt (the HUD's Salts ring calls this); it works after SALT_CAST seconds. Returns true if begun.
func use_salt(id: String) -> bool:
	var why := salt_refusal(id)
	if why != "":
		show_banner(why, true)
		return false
	salt_id = id
	salt_t = SALT_CAST
	show_banner("%s…" % Items.ITEMS[id]["name"], true)
	return true


func cancel_salt(why: String) -> void:
	if salt_id != "":
		salt_id = ""
		show_banner(why, true)


func tick_salt(delta: float) -> void:
	if salt_id == "":
		return
	salt_t -= delta
	if salt_t > 0.0:
		return
	var id := salt_id
	salt_id = ""
	var dt: Vector2i = drift_tile() if Items.ITEMS[id]["salt"] == "drift" else world.NO_SECTOR
	if Items.ITEMS[id]["salt"] == "drift" and dt == world.NO_SECTOR:
		show_banner("No free ground far enough", true)
		return
	if not inv.use_salt(id):
		return
	match Items.ITEMS[id]["salt"]:
		"home":
			load_map("saltmere", "S")
		"day":
			load_map(map_def["mouth"][0], map_def["mouth"][1])
		"drift":
			stop_step()   # T158
			player = dt
			stand_here()
			draw_grid = Vector2(dt)
			attack_target = null
			world.update_sectors(true)


# T69: a save made out of town loads where it was made. T169: in Saltmere on its tile if a way leads from it to the plaza
# (else the plaza, where he already stands); a dungeon's first floor at its start (its `<` leads straight out), a lower
# floor or a boss chamber beside its stair up. A room in town (the inn, a house) wakes him on the plaza.
func resume_position() -> void:
	behind_start = false
	var sm: String = inv.saved_map
	var t: Vector2i = inv.saved_tile
	var def: Dictionary = Maps.MAPS.get(sm, Dungeons.FLOORS.get(sm, {}))
	if def.has("mouth"):
		load_map(sm, "u" if def["portals"]["<"].get("stair", false) else "S")
	elif sm == "saltmere" and map_id == sm:
		if is_solid(t):      # T171: a save made where a house's wall now stands wakes him beside it
			t = beside(t)
		if t != player and way_between(t, markers["S"]):
			load_map(sm, t)


# T171: the nearest tile to `t` with a way to the plaza (`t` itself if none is within 8).
func beside(t: Vector2i) -> Vector2i:
	for r in range(1, 9):
		var best := t
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var q := t + Vector2i(dx, dy)
				if maxi(absi(dx), absi(dy)) == r and way_between(q, markers["S"]) \
						and (best == t or (q - t).length_squared() < (best - t).length_squared()):
					best = q
		if best != t:
			return best
	return t


func drop_loot(m: Dictionary) -> void:
	var drops: Array = []
	for e: Dictionary in Items.LOOT.get(m["type"], []):
		if randf() >= float(e["chance"]):
			continue
		if e.has("gold"):
			drops.append({"id": "gold", "gold": randi_range(e["gold"][0], e["gold"][1])})
		elif e.has("item"):
			drops.append({"id": e["item"], "gold": 0})
		elif e.has("one_of"):
			var pool: Array = e["one_of"]
			drops.append({"id": Items.own(pool[randi() % pool.size()], inv.hero_class), "gold": 0})
		elif e.has("stone"):   # T124: one of the six at that grade
			drops.append({"id": stones.roll(str(e["stone"])), "gold": 0})
	var rich: bool = m["elite"] and not m.get("summoned", false)      # T209: one that a boss calls up pays what its row says
	var sg: int = stones.elite_grade(m["type"]) if rich else -1
	if sg >= 0 and randf() < Stones.Data.ELITE_STONE:   # T124: an elite's extra roll may be a stone, one grade up
		drops.append({"id": stones.roll(Stones.Data.GRADES[sg]), "gold": 0})
	elif rich:
		var order: Array = ["common", "magic", "rare"]
		var low := 2
		for e: Dictionary in Items.LOOT.get(m["type"], []):
			if e.has("one_of"):
				for id: String in e["one_of"]:
					low = mini(low, order.find(Items.ITEMS[id]["rarity"]))
		var tier: String = order[mini(low + 1, 2)]
		var pool: Array = Items.elite_pool(tier, map_id.begins_with("hollow"))
		if not pool.is_empty():
			drops.append({"id": Items.own(pool[randi() % pool.size()], inv.hero_class), "gold": 0})
	var spots: Array[Vector2i] = []
	for b: Dictionary in quests.bounties(m["type"]):   # T129c: a pelt for the captain, off a beast by the road
		if trade_road.near_road(m["pos"]) and randf() < float(b["chance"]):
			drops.append({"id": b["target"], "gold": 0})
	spots = drop_spots(m["pos"], drops.size())
	for i in drops.size():
		var d: Dictionary = drops[i]
		d["tile"] = spots[i]
		d["age"] = 0.0
		ground_items.append(d)


# Free floor tiles near centre, closest first, one item per tile where possible. T169: none on a door's tile, nor where no
# way leads from the hero (a tile walled in, the barracks' yard without leave).
func drop_spots(centre: Vector2i, n: int) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for r in range(0, 4):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if out.size() >= n or maxi(absi(dx), absi(dy)) != r:
					continue
				var t := centre + Vector2i(dx, dy)
				if t == player or t in out or item_at(t) or not loot_ok(t):
					continue
				out.append(t)
	while out.size() < n:
		out.append(centre if loot_ok(centre) else out[0] if not out.is_empty() else player)
	return out


func loot_ok(t: Vector2i) -> bool:
	for p: Dictionary in portals:
		if p["tile"] == t:
			return false
	return way_between(t, player) and not guard_yard.keeps_out(t)


func item_at(t: Vector2i) -> bool:
	for gi: Dictionary in ground_items:
		if gi["tile"] == t:
			return true
	return false


func item_icon(id: String) -> Texture2D:
	if not item_icons.has(id):
		var path := "res://items/%s.png" % id
		item_icons[id] = load(path) if ResourceLoader.exists(path) else null
	return item_icons[id]


func pick_up_at(t: Vector2i, everything: bool) -> void:
	var shown := 0
	var above := grid_to_screen(Vector2(t)) + Vector2(0, -140)
	var i := 0
	while i < ground_items.size():     # T182: oldest first, so what was just dropped to make room stays down
		var gi: Dictionary = ground_items[i]
		if gi["tile"] != t:
			i += 1
			continue
		if gi["id"] == "gold":
			inv.add_gold(gi["gold"])
			sound.play("coins")
			add_floater(above + Vector2(0, -26 * shown), "+%d gold" % gi["gold"], Color(1.0, 0.82, 0.35))
		elif not everything:
			i += 1
			continue
		elif inv.add(gi["id"]):
			sound.play("pickup")
			add_floater(above + Vector2(-40, -26 * shown), Inventory.info(gi["id"])["name"], Inventory.rarity_color(gi["id"]))
			var full := quests.filled(gi["id"])
			if not full.is_empty():
				show_banner("Bounty filled: %s - return to %s" % [full["title"], full["giver"]])
		else:
			add_floater(above + Vector2(0, -26 * shown), "Bag full", Color(1.0, 0.5, 0.4))
			shown += 1
			i += 1
			continue
		ground_items.remove_at(i)
		shown += 1


# Cinder Step's floor (T122): foes standing on a smouldering tile take a quarter of a hit a second.
func tick_smoulders(delta: float) -> void:
	var hit := 0.0   # one hit, rolled once a frame; each floor burns its share of it ("dot")
	if not smoulders.is_empty():
		hit = float(hero_roll(1.0, true)[0])
	for s: Dictionary in smoulders:
		if float(s.get("wait", 0.0)) > 0.0:
			s["wait"] -= delta
			continue
		var dt := minf(delta, float(s["t"]))
		s["t"] -= delta
		s["acc"] += float(s.get("hit", hit)) * float(s.get("dot", 0.25)) * dt      # "hit": one of the party left it, with a blow of their own
	var keep := []
	for s: Dictionary in smoulders:
		if float(s["t"]) > 0.0:
			keep.append(s)
	for s: Dictionary in smoulders:
		var whole := int(s["acc"])
		if whole <= 0:
			continue
		s["acc"] -= whole
		for m: Dictionary in monsters:
			if m["alive"] and m["pos"] == s["tile"]:
				m["raw"] = true
				mobs.hurt_monster(m, whole, false, party.NUMBERS if s.has("hit") else Color(1.0, 0.5, 0.15), false, s.has("hit"))
				m["raw"] = false
	smoulders = keep


# ---------------------------------------------------------------- frame


func update_ui(delta: float) -> void:
	# a panel shuts when he walks off from the one who opened it, or dies
	if shop_ui.visible and (hero_dead or not folk.near("shop", TRADE_LEAVE)):
		shop_ui.visible = false
	if train_ui.visible and (hero_dead or not folk.near("train", TRADE_LEAVE)):
		train_ui.visible = false
	if boat.visible and (hero_dead or not npcs.any(func(n): return is_same(n, boat.npc) and cheb(n["pos"] - player) <= TRADE_LEAVE)):
		boat.close()
	if quest_ui.visible and (hero_dead or not folk.near("quest", TRADE_LEAVE)):
		quest_ui.close()
	if party_ui.visible and (hero_dead or not folk.near("party", TRADE_LEAVE)):
		party_ui.close()
	hud.refresh()
	banner_t = maxf(0.0, banner_t - delta)
	if banner_t <= 0.0 and not banner_queue.is_empty():
		show_banner(banner_queue.pop_front())
	banner.modulate.a = clampf(banner_t, 0.0, 1.0)


func _process(delta: float) -> void:
	if outside.taking:     # T128: one frame held while the town is taken from the door
		return
	if map_def.get("day_night", false):
		daynight.advance(delta)
		shadow_root.modulate = Color(1, 1, 1, daynight.shadow_strength())
	mobs.update_monsters(delta)
	folk.update_npcs(delta)
	painter.update_floaters(delta)
	if hero_dead:
		dead_time = 0.0 if run_back.fights_on() else dead_time + delta     # T204: he watches those who still stand
		if dead_time > HERO_RESPAWN:
			respawn_hero()
	elif not attacking and not moving:
		decide_hero_action()
		if not moving:
			step_over = 0.0
		if outside.taking:
			return
	camera.position = grid_to_screen(draw_grid)
	world.update_sectors()     # T60: blocks, props and shadows only round the hero
	update_hero(delta)
	sync_actor_shadows()
	shallows.tick()
	release_sheets(delta)
	light.tick(delta)
	update_ui(delta)
	fx.tick(delta)
	landmarks.tick()
	painter.update_lights()
	sound.follow(map_id, map_def, player, map_def.get("day_night", false) and daynight.lamps_on())
	painter.update_prop_fade()
	fx_layer.queue_redraw()
	overlay.queue_redraw()
	minimap.track(player)
	map_view.track(player)
	if minimap.visible:
		minimap.queue_redraw()
	if map_view.visible:
		map_view.queue_redraw()


# 2026-12-26 (the owner's phone ran hot): the picture at the phone's own resolution, or drawn 720 high (1600x720 on a 20:9 phone,
# under half the pixels) and scaled up, softer. The size of everything and where a tap lands are the same.
func set_picture() -> void:
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_VIEWPORT if inv.light_picture else Window.CONTENT_SCALE_MODE_CANVAS_ITEMS


func diamond(c: Vector2, k := 1.0) -> PackedVector2Array:
	var hw := TILE_W * 0.5 * k
	var hh := TILE_H * 0.5 * k
	return PackedVector2Array([c + Vector2(0, -hh), c + Vector2(hw, 0), c + Vector2(0, hh), c + Vector2(-hw, 0)])


