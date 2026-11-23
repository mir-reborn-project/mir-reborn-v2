extends Node2D

const VERSION := "v0.0.1"
const DEV_MENU := true   # the phone dev menu (dev_menu.gd); false hides its button
const TILE_W := 96
const TILE_H := 64
const STEP_TIME := 0.18
const WALL_H := 44.0

const GROUND_DROP := 4.0
const IDLE_FPS := 12.0
const RUN_FPS := 30.0
const ATTACK_FPS := 30.0
const DEATH_FPS := 20.0
const APPEAR_FPS := 24.0

# Character sprites: packed by tools/pack_sprites.py into sprites/<set>/<Anim>_<dir>.png;
# Sprites.SPRITES holds each sheet's layout and where the feet are.
const Sprites := preload("res://data/sprites.gd")
const Props := preload("res://data/props.gd")

const Maps := preload("res://data/maps.gd")
const Interiors := preload("res://data/interiors.gd")
const Gyms := preload("res://data/gyms.gd")
const MonsterTypes := preload("res://data/monster_types.gd")
const Items := preload("res://data/items.gd")
const Inventory := preload("res://inventory.gd")
const Quests := preload("res://quests.gd")
const QuestData := preload("res://data/quests.gd")
const InventoryUI := preload("res://inventory_ui.gd")
const Hud := preload("res://hud.gd")
const ShopUI := preload("res://shop_ui.gd")
const DevMenu := preload("res://dev_menu.gd")
const QuestUI := preload("res://quest_ui.gd")
const TalentUI := preload("res://talent_ui.gd")
const Talents := preload("res://talents.gd")
const Abilities := preload("res://abilities.gd")
const Feedback := preload("res://feedback.gd")
const Sound := preload("res://sound.gd")
const DayNight := preload("res://daynight.gd")
const ChatUI := preload("res://chat_ui.gd")
const Chatter := preload("res://data/chatter.gd")
const Classes := preload("res://data/classes.gd")

# Placeholder numbers: tune by playing
const HERO_MAX_HP := 80
const HERO_DMG_MIN := 4
const HERO_DMG_MAX := 8
const HERO_RESPAWN := 3.0
const REGEN_DELAY := 4.0      # seconds without taking damage before regen starts
const REGEN_RATE := 6.0       # HP per second once regenerating
const POTIONS_MAX := 5
const POTION_HEAL := 25
const POTION_COOLDOWN := 1.5
const TONIC_RESTORE := 30
const MP_REGEN_BASE := 0.5    # mana per second, plus MP_REGEN_PCT of max
const MP_REGEN_PCT := 0.02
const CORPSE_TIME := 2.5
const LEASH := 10             # tiles a monster will chase from home before giving up

const BOSS_CAST_TIME := 1.6
const BOSS_FIRST_CAST := 5.0
const BOSS_CAST_GAP := 9.0
const BOSS_CAST_GAP_ENRAGED := 6.0
const BOSS_SLAM_DMG := 20
const BOSS_FIREFALL_DMG := 16
const FLOOR_SPAN := 8.0     # floor.png covers 8x8 tiles
const TOP_SPAN := 4.0       # wall_top.png covers 4x4 tiles
const SIDE_SPAN := 4.0      # wall_side.png covers 4 tiles along a wall run
const MAX_LIGHTS := 24      # must match lighting.gdshader
const DOOR_H := 100.0       # height of timber doorway frames
const WALL_ALT_CHANCE := 0.3  # share of wall blocks using wall_side_1.png
const LABEL_RANGE := 7      # tiles within which ground loot shows its name
const CHUNK := 16          # ground is built as meshes per CHUNK x CHUNK tiles, then cached by Godot
const WaterShader := preload("res://water.gdshader")
const GroundShader := preload("res://ground.gdshader")
const HeroLook := preload("res://hero_look.gd")
const SeeThroughShader := preload("res://see_through.gdshader")
const SEE_THROUGH_R := 100.0  # px: radius of the window through things in front of the hero
const SPLAT_MAX := 8
const GROUND_LAYER_PX := 384   # ground texture size in the splat Texture2DArray
const ATLAS_W := 2048         # decal/glow atlas width          # ground types ground.gdshader can blend on one map
const WILD_WALK := 1.4      # T58: wild animals, tiles per second walking; running is 2.5 times that
const WILD_FLY := 5.0
const AI_SLEEP := 20        # monsters/NPCs further than this (tiles) don't think
const SENTRY_RANGE := 5     # tiles within which sentries strike monsters
const SENTRY_COOLDOWN := 0.9
const THRALL_SPEED := 4.5   # tiles a second
const PROP_BASE := 12.0     # px from a prop image's bottom edge to the tile centre
const MINIMAP_SCALE := 1.15
const SLICE_W := 16         # building sprites are cut into columns this wide for depth sorting
const BLD_BOTTOM := 20      # must match BOTTOM in tools/render_buildings.py

const NPC_TYPES := {
	"sentry": {"names": ["Sentry"], "set": "sentry", "tint": Color(1, 1, 1), "scale": 1.05, "wander": 0, "col": Color(0.55, 0.75, 1.0)},
	# T51: the Saltbinder's bound Drowned (spawned by Bind the Drowned, never placed by a map)
	# T58: the wood's animals (update_wild); "wild" ones graze, run from the hero, and nobody harms them
	"stag": {"names": ["Red Stag"], "set": "stag", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.8, 0.6, 0.4), "label": false, "wild": true, "blob": 22.0},
	"hind": {"names": ["Hind"], "set": "hind", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.8, 0.6, 0.4), "label": false, "wild": true, "blob": 20.0},
	"boar": {"names": ["Wild Boar"], "set": "boar", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.6, 0.5, 0.4), "label": false, "wild": true, "blob": 18.0},
	"hare": {"names": ["Hare"], "set": "hare", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.8, 0.7, 0.5), "label": false, "wild": true, "blob": 8.0, "alert": 3},
	"rook": {"names": ["Rook"], "set": "rook", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.4, 0.45, 0.6), "label": false, "wild": true, "blob": 7.0, "alert": 3, "flies": true},
	"thrall": {"names": ["Bound Drowned"], "set": "drowned", "tint": Color(0.7, 1.0, 0.8), "scale": 1.0, "wander": 0,
		"col": Color(0.6, 0.95, 0.8), "label": false},
	"townsfolk": {"names": ["Dockhand", "Fishmonger", "Sailor", "Townsfolk", "Net Mender"], "set": "townsfolk",
		"women": ["Fishmonger", "Net Mender"], "tint": Color(1, 1, 1), "scale": 0.97, "wander": 5, "col": Color(0.85, 0.85, 0.8)},
	"farmer": {"names": ["Farmer"], "set": "farmer", "tint": Color(1, 1, 1), "scale": 0.97, "wander": 4, "col": Color(0.9, 0.85, 0.6)},
	# "shop": click to trade (shop_ui.gd); "face": fixed facing instead of a random one
	"merchant": {"names": ["Odric the Pedlar"], "set": "merchant", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(1.0, 0.78, 0.35), "shop": true, "face": "180"},
	# "quest": click to talk to the quest-giver (data/quests.gd)
	"questgiver": {"names": ["Warden Hale"], "set": "warden", "tint": Color(1, 1, 1), "scale": 1.05, "wander": 0,
		"col": Color(0.9, 0.6, 1.0), "quest": "hale", "face": "180"},
	# behind the bar, polishing a tankard (owner request, 2026-11-20: the inn as a tavern)
	"innkeeper": {"names": ["Marta, Innkeeper"], "set": "barkeep", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(1.0, 0.75, 0.5), "face": "180", "nudge": Vector2(0, 0.25)},
	# The Tarred Gull's regulars (owner request, 2026-11-20): one pose and direction each, the seat
	# rendered under them and a tankard they drink from; "nudge" puts them at the bar or the table,
	# "label": false keeps the room free of name tags (they still talk: data/chatter.gd "drinker").
	"drinker_bar": {"names": ["Dockhand"], "set": "drinker_bar", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "045", "nudge": Vector2(0, -0.28), "label": false},
	"drinker_bar2": {"names": ["Sailor"], "set": "drinker_bar2", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "045", "nudge": Vector2(0, -0.28), "label": false},
	"drinker_stand": {"names": ["Net Mender"], "set": "drinker_stand", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "045", "nudge": Vector2(0, -0.35), "label": false},
	"drinker_e": {"names": ["Fisherman"], "set": "drinker_e", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "135", "nudge": Vector2(0.28, 0), "label": false},
	"drinker_w": {"names": ["Cooper"], "set": "drinker_w", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "315", "nudge": Vector2(-0.28, 0), "label": false},
	"drinker_w2": {"names": ["Ropewalker"], "set": "drinker_w2", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.85, 0.8), "face": "315", "nudge": Vector2(-0.28, 0), "label": false},
	# the Tarred Gull's pianist (owner request, 2026-11-20): his "Idle" is the playing loop, rendered
	# facing the piano only; "nudge" (tiles) draws him on his bench at the keys, sorted at his own tile
	# (in front of the piano's last column)
	"pianist": {"names": ["Old Fenn, Pianist"], "set": "pianist", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.85, 0.8, 0.95), "face": "315", "nudge": Vector2(-0.43, -0.5)},
	"gravedigger": {"names": ["Tolvar the Gravedigger"], "set": "gravedigger", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(0.6, 0.85, 0.7), "quest": "tolvar", "face": "180"},
	# T41: a CC0 test character for Gate 9 to judge (only in the Lineup gym)
	# T52: the same test, Quaternius's Regular male in a villager's and a fighter's outfit
}
const TRADE_RANGE := 1       # tiles from the merchant at which the trade panel opens
const TRADE_LEAVE := 3       # walking further than this closes it
const LightingShader := preload("res://lighting.gdshader")

const BOSS_ENRAGE_SPEED := 0.7  # attack interval multiplier when enraged


# One raised isometric block, y-sorted with the actors so it hides what is behind it.
class WallBlock extends Node2D:
	var tile := Vector2i.ZERO
	var h := 44.0
	var top_tex: Texture2D
	var left_tex: Texture2D       # face looking down-left (+y)
	var right_tex: Texture2D      # face looking down-right (+x)
	var left_local := false       # true: texture fits this one face (a door), not the wall run
	var right_local := false
	var tint := Color.WHITE

	func _draw() -> void:
		var hw := TILE_W * 0.5
		var hh := TILE_H * 0.5
		var up := Vector2(0, -h)
		var n := Vector2(0, -hh)
		var e := Vector2(hw, 0)
		var s := Vector2(0, hh)
		var w := Vector2(-hw, 0)
		var x := float(tile.x)
		var y := float(tile.y)
		var one := PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)])
		# Side UVs follow the wall run, so bricks continue from block to block.
		var lu := one if left_local else PackedVector2Array([
			Vector2(x / SIDE_SPAN, 0), Vector2((x + 1) / SIDE_SPAN, 0),
			Vector2((x + 1) / SIDE_SPAN, 1), Vector2(x / SIDE_SPAN, 1)])
		var ru := one if right_local else PackedVector2Array([
			Vector2(-y / SIDE_SPAN, 0), Vector2((1 - y) / SIDE_SPAN, 0),
			Vector2((1 - y) / SIDE_SPAN, 1), Vector2(-y / SIDE_SPAN, 1)])
		var tu := PackedVector2Array([
			Vector2(x - 0.5, y - 0.5) / TOP_SPAN, Vector2(x + 0.5, y - 0.5) / TOP_SPAN,
			Vector2(x + 0.5, y + 0.5) / TOP_SPAN, Vector2(x - 0.5, y + 0.5) / TOP_SPAN])
		draw_polygon(PackedVector2Array([w + up, s + up, s, w]), PackedColorArray([tint * Color(0.82, 0.82, 0.82)]), lu, left_tex)
		draw_polygon(PackedVector2Array([s + up, e + up, e, s]), PackedColorArray([tint * Color(0.6, 0.6, 0.6)]), ru, right_tex)
		var top := PackedVector2Array([n + up, e + up, s + up, w + up])
		draw_polygon(top, PackedColorArray([tint]), tu, top_tex)


# A texture stretched over a vertical face between two ground points (e.g. a cave mouth).
class FaceDecal extends Node2D:
	var tex: Texture2D
	var a := Vector2.ZERO
	var b := Vector2.ZERO
	var h := 90.0

	func _draw() -> void:
		var up := Vector2(0, -h)
		draw_polygon(PackedVector2Array([a + up, b + up, b, a]), PackedColorArray([Color.WHITE]),
			PackedVector2Array([Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]), tex)


# Calls a draw function on the main script with this node as the canvas.
class DrawLayer extends Node2D:
	var fn: Callable

	func _draw() -> void:
		fn.call(self)


# A square of map tiles drawn once; Godot keeps the result and skips it when off screen.
class Chunk extends Node2D:
	var fn: Callable
	var rect: Rect2i
	var meshes: Array = []   # keeps the ground meshes alive while Godot draws them

	func _draw() -> void:
		fn.call(self, rect)


# Whole-map overview in the corner, drawn in the same diamond orientation as the world.
class Minimap extends Control:
	var game
	var tex: Texture2D

	func grid_to_mini(g: Vector2) -> Vector2:
		var k: float = MINIMAP_SCALE
		return Vector2((g.x - g.y) * k + game.map_h * k, (g.x + g.y) * k * 0.66)

	func _draw() -> void:
		if tex == null:
			return
		var k: float = MINIMAP_SCALE
		var w: int = game.map_w
		var h: int = game.map_h
		var corners := PackedVector2Array([grid_to_mini(Vector2(0, 0)), grid_to_mini(Vector2(w, 0)),
			grid_to_mini(Vector2(w, h)), grid_to_mini(Vector2(0, h))])
		var frame := PackedVector2Array()
		for c in corners:
			frame.append(c + (c - size * 0.5).normalized() * 4.0)
		draw_colored_polygon(frame, Color(0.05, 0.04, 0.03, 0.8))
		draw_set_transform_matrix(Transform2D(Vector2(k, k * 0.66), Vector2(-k, k * 0.66), Vector2(h * k, 0)))
		draw_texture(tex, Vector2.ZERO, Color(1, 1, 1, 0.92))
		draw_set_transform_matrix(Transform2D.IDENTITY)
		for p: Dictionary in game.portals:
			if not p.get("needs_clear", false) or game.cleared:
				draw_circle(grid_to_mini(Vector2(p["tile"]) + Vector2(0.5, 0.5)), 3.5, p["color"])
		for n: Dictionary in game.npcs:
			if n["kind"] == "sentry" or n["kind"] == "thrall":
				draw_circle(grid_to_mini(n["draw"] + Vector2(0.5, 0.5)), 1.8, Color(0.5, 0.75, 1.0))
			elif NPC_TYPES[n["kind"]].get("shop", false):
				draw_circle(grid_to_mini(n["draw"] + Vector2(0.5, 0.5)), 3.0, Color(1.0, 0.78, 0.35))
		for m: Dictionary in game.monsters:
			if m["alive"]:
				draw_circle(grid_to_mini(m["draw"] + Vector2(0.5, 0.5)), 1.6, Color(1.0, 0.3, 0.2))
		var hp := grid_to_mini(game.draw_grid + Vector2(0.5, 0.5))
		draw_circle(hp, 3.5, Color.BLACK)
		draw_circle(hp, 2.5, Color.WHITE)


# A flickering torch on a wall face. Lights come from update_lights().
class Torch extends Node2D:
	var outward := Vector2.ZERO
	var phase := 0.0

	func _process(_delta: float) -> void:
		queue_redraw()

	func flame(at: Vector2, w: float, h: float, sway: float, c: Color) -> void:
		draw_colored_polygon(PackedVector2Array([
			at + Vector2(-w * 0.5, 0), at + Vector2(-w * 0.4 + sway * 0.5, -h * 0.45),
			at + Vector2(sway, -h), at + Vector2(w * 0.4 + sway * 0.5, -h * 0.45),
			at + Vector2(w * 0.5, 0), at + Vector2(0, w * 0.3)]), c)

	func _draw() -> void:
		var t := Time.get_ticks_msec() / 1000.0
		var base := Vector2(0, -WALL_H * 0.55)
		var tip := base + outward * 7 + Vector2(0, -12)
		draw_rect(Rect2(base + Vector2(-4, -2), Vector2(8, 10)), Color(0.1, 0.09, 0.08))
		draw_line(base + Vector2(0, 4), tip, Color(0.3, 0.2, 0.12), 4.0)
		var f := 1.0 + 0.15 * sin(t * 13.0 + phase) + 0.1 * sin(t * 7.3 + phase * 2.0)
		var sway := 2.5 * sin(t * 5.0 + phase)
		draw_circle(tip + Vector2(0, -6), 18 * f, Color(1.0, 0.5, 0.1, 0.16))
		flame(tip, 12 * f, 24 * f, sway, Color(1.0, 0.42, 0.08))
		flame(tip, 8 * f, 16 * f, sway * 0.7, Color(1.0, 0.72, 0.22))
		flame(tip, 4 * f, 9 * f, sway * 0.4, Color(1.0, 0.95, 0.7))


# Upright timber of a doorway frame.
class DoorPost extends Node2D:
	var wood: Texture2D

	func _draw() -> void:
		var w := 7.0
		var pts := PackedVector2Array([Vector2(-w, 0), Vector2(w, 0), Vector2(w, -DOOR_H), Vector2(-w, -DOOR_H)])
		var uv := PackedVector2Array([Vector2(0, DOOR_H / 128.0), Vector2(1, DOOR_H / 128.0), Vector2(1, 0), Vector2(0, 0)])
		draw_polygon(pts, PackedColorArray([Color(0.9, 0.9, 0.9)]), uv, wood)
		pts.append(pts[0])
		draw_polyline(pts, Color(0.08, 0.05, 0.03), 1.5)
		draw_rect(Rect2(Vector2(-w - 2, -DOOR_H - 6), Vector2(w * 2 + 4, 8)), Color(0.18, 0.12, 0.08))


# Cross beam of a doorway frame, from a to b (local), at the top of the posts.
class DoorBeam extends Node2D:
	var wood: Texture2D
	var a := Vector2.ZERO
	var b := Vector2.ZERO

	func _draw() -> void:
		var up := Vector2(0, -DOOR_H)
		var th := Vector2(0, 12)
		var pts := PackedVector2Array([a + up, b + up, b + up + th, a + up + th])
		var l := a.distance_to(b) / 128.0
		var uv := PackedVector2Array([Vector2(0, 0), Vector2(0, l), Vector2(1, l), Vector2(1, 0)])
		draw_polygon(pts, PackedColorArray([Color(0.75, 0.75, 0.75)]), uv, wood)
		pts.append(pts[0])
		draw_polyline(pts, Color(0.08, 0.05, 0.03), 1.5)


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
var ground_items: Array = []
var item_icons := {}
var last_pickup_tile := Vector2i(-1, -1)
var inv = Inventory.new()
var bag_ui: Control
var shop_ui: Control
var dev_menu: Control
var god_mode := false   # dev menu: damage_hero does nothing
var quest_ui: Control
var chat_ui: Control
var chat_quiet := 0.0       # seconds until anyone in town may speak again
var talent_ui: Control
var abilities
var feedback := Feedback.new()
var sound := Sound.new()
var ability_buttons := {}
var talents = Talents.new()
var quests = Quests.new()
var quest_with = null        # quest-giver NPC the hero is walking to
var chat_with = null         # villager the hero tapped to talk to
var trade_with = null        # merchant NPC the hero is walking to / trading with
var theme := {}
var decals: Array = []
var glows: Array = []
var ground: PackedInt32Array      # per tile: index into ground_names, -1 = nothing
var ground_names: Array[String] = []
var ground_spans: PackedFloat32Array  # per ground index: tiles covered by one texture
var chunk_nodes: Array = []
var splat_mat: ShaderMaterial    # ground.gdshader, when the map has "splat"
var see_through_mat: ShaderMaterial  # see_through.gdshader, shared by everything faded this frame
# Sun shadows (maps with "sun"): every prop, building column, wall block and actor
# gets a flattened, slanted black copy on the ground. They are drawn into one
# CanvasGroup and faded together, so overlapping shadows never double-darken.
var shadow_root: CanvasGroup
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
var fx_layer: DrawLayer
var minimap: Minimap
var light_rect: ColorRect
var light_mat: ShaderMaterial

var player := Vector2i.ZERO
var target := Vector2i.ZERO
var moving := false
var draw_grid := Vector2.ZERO
var camera: Camera2D
var actors: Node2D
var overlay: Node2D
var hero: Sprite2D
var hero_weapon: Sprite2D  # weapon overlay, child of `hero` (hero_look.gd)
var hero_body_set := "hero_sellsword_m_bare"
var hero_weapon_set := ""
var cast_clip := "Cast"   # T78: the clip an ability plays ("Cast", or the talent's "clip")
var cast_t := 0.0        # seconds left of that clip
var hit_t := 0.0         # seconds left of the Hit clip
const CAST_FPS := 14.0
const HIT_FPS := 14.0
var title_label: Label
var hud: Hud
var banner: Label
var banner_t := 0.0
var facing := "180"
var anim := "Idle"
var anim_time := 0.0
var tex_cache := {}

var hero_hp := HERO_MAX_HP
var hero_dead := false
var dead_time := 0.0
var since_hit := 99.0
var regen_acc := 0.0
var potion_cd := 0.0
var hero_mp := 30
var mp_acc := 0.0
var attacking := false
var attack_hit_done := false
var attack_target = null
var monsters: Array = []
var floaters: Array = []
var flashes: Array = []


# ---------------------------------------------------------------- helpers

func grid_to_screen(g: Vector2) -> Vector2:
	return Vector2((g.x - g.y) * TILE_W * 0.5, (g.x + g.y) * TILE_H * 0.5)


func screen_to_grid(p: Vector2) -> Vector2i:
	var gx := (p.x / (TILE_W * 0.5) + p.y / (TILE_H * 0.5)) * 0.5
	var gy := (p.y / (TILE_H * 0.5) - p.x / (TILE_W * 0.5)) * 0.5
	return Vector2i(roundi(gx), roundi(gy))


func cheb(d: Vector2i) -> int:
	return maxi(absi(d.x), absi(d.y))


func dir_name(step: Vector2i) -> String:
	var v := grid_to_screen(Vector2(step))
	var ang := rad_to_deg(atan2(v.x, -v.y))
	var idx := roundi(ang / 45.0)
	return "%03d" % (posmod(idx, 8) * 45)


func sprite_meta(set_id: String, a: String, dir: String):
	return Sprites.SPRITES.get(set_id, {}).get(a + "_" + dir)


func get_tex(set_id: String, a: String, dir: String) -> Texture2D:
	var key := set_id + "_" + a + "_" + dir
	if not tex_cache.has(key):
		var path := "res://sprites/%s/%s_%s.png" % [set_id, a, dir]
		tex_cache[key] = load(path) if sprite_meta(set_id, a, dir) != null and ResourceLoader.exists(path) else null
	return tex_cache[key]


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
func path_to(from: Vector2i, to: Vector2i) -> Array[Vector2i]:
	var blocked: Array[Vector2i] = []
	var occupied: Array[Vector2i] = [player]
	for m: Dictionary in monsters:
		if m["alive"] and cheb(m["pos"] - from) < 30:
			occupied.append(m["pos"])
	for n: Dictionary in npcs:
		if cheb(n["pos"] - from) < 30:
			occupied.append(n["pos"])
	for p in occupied:
		if p != from and p != to and not astar.is_point_solid(p):
			astar.set_point_solid(p, true)
			blocked.append(p)
	var path := astar.get_id_path(from, to, true)
	for p in blocked:
		astar.set_point_solid(p, false)
	return path


func add_floater(pos: Vector2, text: String, col: Color, pop := false) -> void:
	floaters.append({"pos": pos, "text": text, "col": col, "age": 0.0, "pop": pop})


func show_banner(text: String) -> void:
	banner.text = text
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


# Textures for a map theme live in res://tiles/<theme>/ (see tools/gen_tiles.py,
# tools/gen_props.py). Named textures load on first use; decals, glows and props
# are grouped by kind from their file names (decal_<kind>_<n>.png etc.).
func load_theme(theme_id: String) -> void:
	var dir := "res://tiles/%s/" % theme_id
	theme = {"dir": dir, "id": theme_id, "tex": {}, "decals": {}, "glows": [], "props": {}, "avg": {}, "stem": {}, "shadow": {}}
	var files := Array(ResourceLoader.list_directory(dir))
	files.sort()
	for f: String in files:
		if not f.ends_with(".png"):
			continue
		var stem := f.get_basename()
		if f.begins_with("glow_"):
			theme["glows"].append(load(dir + f))
		elif f.begins_with("decal_") or f.begins_with("prop_"):
			var group: String = "decals" if f.begins_with("decal_") else "props"
			var kind := stem.substr(stem.find("_") + 1)
			kind = kind.substr(0, kind.rfind("_"))
			if not theme[group].has(kind):
				theme[group][kind] = []
			var tex: Texture2D = load(dir + f)
			theme[group][kind].append(tex)
			theme["stem"][tex] = stem
			if group == "props":     # its ground shadow, rendered with it (tools/render_props3d.py)
				var sh := try_tex(dir + "shadow_" + stem.substr(5) + ".png")
				if sh != null:
					theme["shadow"][tex] = sh
	build_decal_atlas()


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


# Packs all decal and glow images into one texture, so they draw in a few batches
# instead of one draw call each. theme["region"][texture] = where it sits in the atlas.
func build_decal_atlas() -> void:
	var texs: Array = theme["glows"].duplicate()
	for kind in theme["decals"]:
		texs.append_array(theme["decals"][kind])
	theme["region"] = {}
	theme["atlas"] = null
	if texs.is_empty():
		return
	# shelf-pack into rows at most ATLAS_W wide (phones: textures <= 2048 px)
	var places := []
	var x := 0
	var y := 0
	var row_h := 0
	for t: Texture2D in texs:
		if x + t.get_width() > ATLAS_W:
			x = 0
			y += row_h + 2
			row_h = 0
		places.append(Vector2i(x, y))
		x += t.get_width() + 2
		row_h = maxi(row_h, t.get_height())
	var img := Image.create(ATLAS_W, y + row_h, false, Image.FORMAT_RGBA8)
	for k in texs.size():
		var t: Texture2D = texs[k]
		var src := t.get_image()
		if src.is_compressed():
			src.decompress()
		src.convert(Image.FORMAT_RGBA8)
		img.blit_rect(src, Rect2i(Vector2i.ZERO, src.get_size()), places[k])
		theme["region"][t] = Rect2(Vector2(places[k]), src.get_size())
	theme["atlas"] = ImageTexture.create_from_image(img)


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
	RenderingServer.set_default_clear_color(Color(0.03, 0.025, 0.025))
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
	shadow_root = CanvasGroup.new()
	shadow_root.fit_margin = 0.0
	shadow_root.clear_margin = 0.0
	add_child(shadow_root)
	fx_layer = DrawLayer.new()
	fx_layer.fn = draw_fx
	add_child(fx_layer)
	actors = Node2D.new()
	actors.y_sort_enabled = true
	actors.texture_repeat = CanvasItem.TEXTURE_REPEAT_DISABLED  # sprite sheets must not wrap
	add_child(actors)
	hero = Sprite2D.new()
	hero.visible = false
	actors.add_child(hero)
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
	light_layer.add_child(light_rect)
	# HP bars and damage numbers: above sprites and darkness, but still in world space
	var overlay_layer := CanvasLayer.new()
	overlay_layer.layer = 2
	overlay_layer.follow_viewport_enabled = true
	add_child(overlay_layer)
	overlay = Node2D.new()
	overlay_layer.add_child(overlay)
	overlay.draw.connect(_draw_overlay)
	inv.load_save()
	refresh_hero_look()
	inv.changed.connect(refresh_hero_look)
	quests.load_save()
	talents.class_of = func() -> String: return inv.hero_class
	talents.load_save(inv.level)
	abilities = Abilities.new(talents)
	talents.changed.connect(func(): hero_hp = mini(hero_hp, max_hp()); hero_mp = mini(hero_mp, max_mp()))
	talents.changed.connect(rebuild_ability_row)
	inv.changed.connect(func(): hero_hp = mini(hero_hp, max_hp()); hero_mp = mini(hero_mp, max_mp()))
	hero_hp = max_hp()
	hero_mp = max_mp()
	build_ui()
	load_map("saltmere", "S")
	if get_tree().get_script() == null:   # test scripts run the game without the start screen
		show_start_screen()


# The start screen (start_screen.gd): the tree is paused and the world's people and
# the HUD hidden behind it until a class is chosen. Returns the screen.
func show_start_screen() -> Control:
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
		update_lights()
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
		layer.queue_free())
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
	var layer := CanvasLayer.new()
	layer.layer = 10
	add_child(layer)
	title_label = make_label(Vector2(520, 4), 16)
	title_label.modulate.a = 0.6
	layer.add_child(title_label)
	hud = Hud.new()
	layer.add_child(hud)
	hud.setup(self)
	ability_buttons = hud.ability_buttons

	banner = make_label(Vector2(0, 150), 40)
	banner.size = Vector2(1280, 60)
	banner.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	layer.add_child(banner)

	minimap = Minimap.new()
	minimap.game = self
	minimap.mouse_filter = Control.MOUSE_FILTER_IGNORE
	minimap.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	layer.add_child(minimap)

	bag_ui = InventoryUI.new()
	bag_ui.visible = false
	layer.add_child(bag_ui)
	bag_ui.setup(inv, stats_text)
	talent_ui = TalentUI.new()
	talent_ui.visible = false
	layer.add_child(talent_ui)
	talent_ui.setup(talents, inv)
	shop_ui = ShopUI.new()
	shop_ui.visible = false
	layer.add_child(shop_ui)
	shop_ui.setup(inv)
	shop_ui.sound = sound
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
	chat_ui = ChatUI.new()
	layer.add_child(chat_ui)
	layer.move_child(chat_ui, 0)   # under the buttons and panels
	quest_ui = QuestUI.new()
	quest_ui.visible = false
	layer.add_child(quest_ui)
	quest_ui.setup(quests)
	quest_ui.complete_requested.connect(func() -> void:
		complete_quest(quest_ui.chain)
		quest_ui.refresh())

	var ui_theme: Theme = preload("res://ui_theme.gd").build()   # stone and gold; a Control only inherits from a Control parent, so each panel gets it
	for p: Control in [bag_ui, talent_ui, shop_ui, quest_ui, chat_ui, dev_menu]:
		if p != null:
			p.theme = ui_theme
	bag_ui.drop_requested.connect(func(id: String) -> void:
		ground_items.append({"tile": player, "id": id, "gold": 0, "age": 0.0})
		last_pickup_tile = player)


func toggle_talents() -> void:
	var was: bool = talent_ui.visible
	bag_ui.visible = false
	shop_ui.visible = false
	quest_ui.close()
	if was:
		talent_ui.close()
	else:
		talent_ui.open()


func toggle_bag() -> void:
	talent_ui.close()
	bag_ui.visible = not bag_ui.visible
	shop_ui.visible = false
	quest_ui.close()
	if bag_ui.visible:
		bag_ui.refresh()


# Merchant whose figure is under the screen point p, or null.
func shop_npc_at(p: Vector2):
	for n: Dictionary in npcs:
		if NPC_TYPES[n["kind"]].get("shop", false):
			if (grid_to_screen(n["draw"]) + Vector2(0, -45)).distance_to(p) < 55.0:
				return n
	return null


# Quest-giver whose figure is under the screen point p, or null.
func quest_npc_at(p: Vector2):
	for n: Dictionary in npcs:
		if NPC_TYPES[n["kind"]].get("quest", "") != "":
			if (grid_to_screen(n["draw"]) + Vector2(0, -45)).distance_to(p) < 55.0:
				return n
	return null


# Talking to the quest-giver: opens the conversation window (quest_ui.gd).
func talk_to_giver(n: Dictionary) -> void:
	var d: Vector2i = n["pos"] - player
	facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
	n["greet"] = true
	n["anim_t"] = 0.0
	bag_ui.visible = false
	talent_ui.close()
	shop_ui.visible = false
	quest_ui.open(NPC_TYPES[n["kind"]]["quest"])


# Pays out the finished current quest of a chain (called by the window's Complete button).
func complete_quest(chain: String) -> void:
	var i: int = quests.current(chain)
	if i < 0 or not quests.started(chain) or not quests.is_complete(chain, i):
		return
	var q: Dictionary = quests.list(chain)[i]
	quests.pay_out(chain)
	inv.gold += int(q["gold"])
	var msg := "%s: %s (+%d gold" % [quests.giver(chain), q["done_text"], int(q["gold"])]
	if q.has("item"):
		if inv.add(q["item"]):
			msg += ", " + Items.ITEMS[q["item"]]["name"]
		else:
			ground_items.append({"tile": player, "id": q["item"], "gold": 0, "age": 0.0})
			msg += ", item dropped (bag full)"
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
	var d: Vector2i = n["pos"] - player
	facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
	n["greet"] = true
	n["anim_t"] = 0.0
	bag_ui.visible = false
	talent_ui.close()
	quest_ui.close()
	shop_ui.open(n["name"])


func stats_text() -> String:
	var d: Vector2i = inv.bonus_dmg()
	return "Level %d (XP %d/%d)    HP %d / %d    Damage %d-%d    Regen %.1f/s" % [
		inv.level, inv.xp, Inventory.xp_to_next(inv.level), hero_hp, max_hp(),
		HERO_DMG_MIN + d.x + (inv.level_dmg() + talents.bonus_dmg()), HERO_DMG_MAX + d.y + (inv.level_dmg() + talents.bonus_dmg()), inv.bonus_regen() + talents.bonus_regen()]


func class_data() -> Dictionary:
	var c: Dictionary = Classes.find(inv.hero_class)
	return c if not c.is_empty() else Classes.find("sellsword")


func max_mp() -> int:
	var c := class_data()
	return int(c["mp"]) + int(c["mp_per_level"]) * (inv.level - 1) + int(talents.total("mp"))


func mp_regen() -> float:
	return MP_REGEN_BASE + MP_REGEN_PCT * max_mp() + talents.total("mp_regen")


func max_hp() -> int:
	return int(class_data()["hp"]) + inv.bonus_hp() + inv.level_hp() + talents.bonus_hp()


# The dev menu's edited copies of a map's "lights" and "fires" (T35); not saved.
var dev_overrides := {}


func map_fire_defs() -> Array:
	if dev_overrides.has(map_id):
		return dev_overrides[map_id]["fires"]
	return map_def.get("fires", [])


func rebuild_map_lights() -> void:
	map_lights.clear()
	var defs: Array = dev_overrides[map_id]["lights"] if dev_overrides.has(map_id) else map_def.get("lights", [])
	for ml: Dictionary in defs:
		map_lights.append({"pos": grid_to_screen(Vector2(ml["tile"])) + Vector2(0, -float(ml["lift"])), "radius": ml["radius"],
			"strength": ml["strength"], "phase": float(map_lights.size()) * 2.1})


func load_map(id: String, at) -> void:   # at: a marker char, or the Vector2i tile to stand on
	for m: Dictionary in monsters:
		(m["spr"] as Node).queue_free()
	monsters.clear()
	for n: Dictionary in npcs:
		(n["spr"] as Node).queue_free()
	npcs.clear()
	if chat_ui != null:
		chat_ui.clear_bubbles()
	for w: Node in wall_nodes:
		w.queue_free()
	wall_nodes.clear()
	props_by_tile.clear()
	tall_props.clear()
	faded.clear()
	buildings.clear()
	floaters.clear()
	flashes.clear()
	bolts.clear()
	fire_rings.clear()
	if abilities != null:
		abilities.power = 0
	attack_target = null
	attacking = false
	chat_with = null
	trade_with = null
	if shop_ui != null:
		shop_ui.visible = false
		talent_ui.close()
		quest_ui.close()

	map_id = id
	quest_event("reach", id)
	map_def = Maps.MAPS[id] if Maps.MAPS.has(id) else (Gyms.GYMS[id] if Gyms.GYMS.has(id) else Interiors.build(id))
	var sun_def: Dictionary = map_def.get("sun", {})
	sun = Props.SUN if map_def.has("sun") else Vector2.ZERO
	shadow_root.visible = sun != Vector2.ZERO
	var shade: Color = sun_def.get("colour", Color.BLACK)
	shadow_root.self_modulate = Color(1, 1, 1, float(sun_def.get("alpha", 0.5)))
	shadow_root.modulate = Color.WHITE
	shadow_tint = shade
	tex_cache.clear()   # sheets not used on the new map get freed
	load_theme(map_def.get("theme", id))
	decals.clear()
	glows.clear()
	water_tiles.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(id)  # same clutter every visit
	var rows: Array = map_def["rows"]
	map_h = rows.size()
	map_w = 0
	for r: String in rows:
		map_w = maxi(map_w, r.length())
	astar = AStarGrid2D.new()
	astar.region = Rect2i(0, 0, map_w, map_h)
	astar.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	astar.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	astar.update()

	var gdefs: Dictionary = map_def.get("ground", {})
	var bdefs: Dictionary = map_def.get("blocks", {})
	var propdefs: Dictionary = map_def.get("props", {})
	var structdefs: Dictionary = map_def.get("structures", {})
	var npcdefs: Dictionary = map_def.get("npcs", {})
	var spawns: Dictionary = map_def.get("spawns", {})
	var pdefs: Dictionary = map_def.get("portals", {})
	var impassable: Array = map_def.get("impassable_ground", [])
	ground_names.clear()
	var gindex := {}
	for c: String in gdefs:
		var gname: String = gdefs[c]
		if not gindex.has(gname):
			gindex[gname] = ground_names.size()
			ground_names.append(gname)
	var default_ground: String = map_def.get("default_ground", "")
	if default_ground != "" and not gindex.has(default_ground):
		gindex[default_ground] = ground_names.size()
		ground_names.append(default_ground)
	ground_spans = PackedFloat32Array()
	var spans: Dictionary = map_def.get("ground_span", {})
	for gname in ground_names:
		ground_spans.append(float(spans.get(gname, FLOOR_SPAN)))
	ground = PackedInt32Array()
	ground.resize(map_w * map_h)
	ground.fill(-1)

	# Pass 1: what each character is.
	var chars: Array[String] = []
	var inherit: Array[Vector2i] = []   # walkable markers and props take their neighbours' ground
	floor_tiles.clear()
	torches.clear()
	rebuild_map_lights()
	for fire: Dictionary in map_fire_defs():
		add_fire_glow(fire)
	lamps.clear()
	door_lamps.clear()
	lamp_glows.clear()
	var lighthouse_tiles: Array[Vector2i] = []
	var door_tiles := {}
	var block_tiles: Array[Vector2i] = []
	var prop_tiles: Array[Vector2i] = []
	markers.clear()
	portals.clear()
	cleared = false
	for y in map_h:
		var row: String = rows[y]
		for x in map_w:
			var ch := row[x] if x < row.length() else " "
			chars.append(ch)
			var t := Vector2i(x, y)
			if ch == " ":
				astar.set_point_solid(t, true)
			elif bdefs.has(ch):
				astar.set_point_solid(t, true)
				block_tiles.append(t)
				if map_def.get("buildings", {}).get(ch, "") == "lighthouse":
					lighthouse_tiles.append(t)
				if map_def.get("buildings", {}).has(ch):
					inherit.append(t)   # ground under a building shows round its edges
			elif gdefs.has(ch):
				ground[y * map_w + x] = gindex[gdefs[ch]]
				if ch in impassable:
					astar.set_point_solid(t, true)
					water_tiles.append(t)
				else:
					floor_tiles.append(t)
			elif structdefs.has(ch):
				astar.set_point_solid(t, true)
				inherit.append(t)
			elif propdefs.has(ch):
				astar.set_point_solid(t, true)
				prop_tiles.append(t)
				inherit.append(t)
				if str(propdefs[ch]) == "lamppost":
					var foot := grid_to_screen(Vector2(t))
					lamps.append(foot + Vector2(0, -DayNight.LAMP_FOOT_LIFT))
					var glow := DayNight.build_glow(foot)
					actors.add_child(glow)
					wall_nodes.append(glow)
					lamp_glows.append(glow)
			else:
				floor_tiles.append(t)
				inherit.append(t)
				if ch != "." and ch != "*":
					markers[ch] = t

	if not lighthouse_tiles.is_empty():
		var lc := Vector2.ZERO
		for t: Vector2i in lighthouse_tiles:
			lc += Vector2(t)
		lamps.append(grid_to_screen(lc / lighthouse_tiles.size()) + Vector2(0, -260))

	# Pass 2: markers and props take the most common ground around them.
	for t in inherit:
		var counts := {}
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				var n := t + Vector2i(dx, dy)
				if n.x >= 0 and n.y >= 0 and n.x < map_w and n.y < map_h:
					var g := ground[n.y * map_w + n.x]
					if g >= 0:
						counts[g] = counts.get(g, 0) + 1
		var best := gindex.get(default_ground, -1) as int
		var most := 0
		for g in counts:
			if counts[g] > most:
				most = counts[g]
				best = g
		ground[t.y * map_w + t.x] = best

	# Pass 3: things standing on tiles.
	var decal_defs: Dictionary = map_def.get("decals", {})
	var glow_chance: float = map_def.get("glow_chance", 0.0)
	for t in floor_tiles:
		var ch: String = chars[t.y * map_w + t.x]
		var gname := ground_name(t)
		var roll := rng.randf()
		if pdefs.has(ch):
			var p: Dictionary = (pdefs[ch] as Dictionary).duplicate()
			p["tile"] = t
			portals.append(p)
			continue
		if (ch == "*" or roll < glow_chance) and not theme["glows"].is_empty():
			glows.append({"tile": t, "tex": pick(theme["glows"], rng), "phase": rng.randf() * TAU, "vent": ch == "*"})
		elif decal_defs.has(gname) and roll >= glow_chance:
			# share = decals per tile on average: 1.4 -> one, plus a second 40% of the time.
			# An optional third value clumps them: thick patches with bare ground between.
			var dd: Array = decal_defs[gname]
			var share := float(dd[1])
			if dd.size() > 2:
				share *= lerpf(1.0, 2.4 * smoothstep(0.38, 0.72, patch_noise(t, 5.0)), float(dd[2]))
			var n := int(share) + (1 if rng.randf() < share - int(share) else 0)
			var spread := 1.0 if n <= 1 else 2.2
			for i in n:
				var kind: String = pick(dd[0], rng)
				if theme["decals"].has(kind):
					var dtex: Texture2D = pick(theme["decals"][kind], rng)
					var d := {"tile": t, "tex": dtex,
						"off": Vector2(rng.randf_range(-12, 12), rng.randf_range(-6, 6)) * spread,
						"flip": rng.randf() < 0.5}
					var da = sprite_anchor(dtex)
					if da != null:       # a 3D render with its shadow baked in: exact spot, never mirrored
						d["anchor"] = da
						d["flip"] = false
					decals.append(d)
		if ch == "d":
			door_tiles[t] = true
		if spawns.has(ch):
			spawn_monster(spawns[ch], t)
		if npcdefs.has(ch):
			spawn_npc(npcdefs[ch], t, rng)
			if map_def.get("crowds", false) and npcdefs[ch] in Chatter.GROUP_KINDS:
				spawn_group(npcdefs[ch], t)

	# Decals a map places by hand (the inn's rug): 3D renders with their shadow baked in.
	for fd: Dictionary in map_def.get("fixed_decals", []):
		var list: Array = theme["decals"].get(fd["kind"], [])
		if list.is_empty():
			continue
		var fpos: Vector2 = fd["at"]
		var ft := Vector2i(fpos.round())
		var ftex: Texture2D = list[0]
		var fa = sprite_anchor(ftex)
		if fa != null:
			decals.append({"tile": ft, "tex": ftex, "off": grid_to_screen(fpos) - grid_to_screen(Vector2(ft)),
				"flip": false, "anchor": fa})

	# Pre-rendered buildings replace their blocks (the tiles stay solid).
	var covered := place_buildings(chars)
	place_structures(chars)
	# Blocks: only those touching open ground are built; the rest stays as void.
	for t in block_tiles:
		if covered.has(t):
			continue
		var touches := false
		for dy in range(-1, 2):
			for dx in range(-1, 2):
				if not is_solid(t + Vector2i(dx, dy)) or ground_at(t + Vector2i(dx, dy)) >= 0:
					touches = true
		if touches:
			build_block(t, bdefs[chars[t.y * map_w + t.x]])
	for t in prop_tiles:
		build_prop(t, propdefs[chars[t.y * map_w + t.x]])
	for t: Vector2i in door_tiles:
		build_door(t, door_tiles)
	build_block_shadows()

	player = (at as Vector2i) if at is Vector2i else markers.get(at, markers["S"])
	target = player
	draw_grid = Vector2(player)
	moving = false
	ground_items.clear()
	last_pickup_tile = player
	refill_potions()
	build_chunks()
	build_minimap()
	title_label.text = "Mir Reborn %s  —  %s" % [VERSION, map_def["name"]]
	show_banner(map_def["name"])
	spawn_wildlife()


func ground_at(t: Vector2i) -> int:
	if t.x < 0 or t.y < 0 or t.x >= map_w or t.y >= map_h:
		return -1
	return ground[t.y * map_w + t.x]


func ground_name(t: Vector2i) -> String:
	var g := ground_at(t)
	return ground_names[g] if g >= 0 else ""


func build_block(t: Vector2i, def: Dictionary) -> void:
	var wb := WallBlock.new()
	wb.tile = t
	wb.h = float(def.get("h", WALL_H))
	wb.top_tex = ttex(def.get("top", ""))
	var side := ttex(def.get("side", ""))
	if def.has("side_alt") and tile_rand(t + Vector2i(7, 3)) < WALL_ALT_CHANCE:
		side = ttex(def["side_alt"])
	wb.left_tex = side
	wb.right_tex = side
	if def.has("door"):
		# The door goes on whichever face looks onto open ground.
		if not is_solid(t + Vector2i(0, 1)):
			wb.left_tex = ttex(def["door"])
			wb.left_local = true
		elif not is_solid(t + Vector2i(1, 0)):
			wb.right_tex = ttex(def["door"])
			wb.right_local = true
	var v := 0.9 + 0.12 * tile_rand(t)
	wb.tint = Color(v, v, v)
	wb.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	wb.position = grid_to_screen(Vector2(t))
	actors.add_child(wb)
	wall_nodes.append(wb)
	if def.has("cave"):
		var fd := FaceDecal.new()
		fd.tex = ttex(def["cave"])
		fd.h = wb.h * 0.92
		# Sorts just after the next cliff block along, so neither block covers it.
		fd.position = grid_to_screen(Vector2(t) + Vector2(0.5, 0.5)) + Vector2(0, 2)
		fd.a = grid_to_screen(Vector2(t) + Vector2(-0.5, 0.5)) - fd.position
		fd.b = grid_to_screen(Vector2(t) + Vector2(1.5, 0.5)) - fd.position
		actors.add_child(fd)
		wall_nodes.append(fd)
	place_torch(t)


# ---------------------------------------------------------------- sun shadows

# Maps a sprite's local space onto the ground: a pixel h px above the sprite's
# origin lands h * sun further along the ground. The sun (data/props.gd) shines
# from the viewer's upper left, so shadows fall to the right and away: a thing's
# shadow starts behind its own feet and shows beside it.
func shadow_xform(spr: Sprite2D) -> Transform2D:
	var sc := spr.scale
	return Transform2D(Vector2(sc.x, 0), Vector2(-sun.x, -sun.y) * sc.y, spr.position)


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
# on the sunny side. Freed with the map.
func add_shadow(spr: Sprite2D) -> void:
	if sun == Vector2.ZERO:
		return
	var sh := make_shadow(spr)
	var tex := spr.texture
	var top := spr.offset.y - tex.get_height() * 0.5       # local y of the image's top edge
	sh.centered = false
	sh.offset = Vector2(spr.offset.x - tex.get_width() * 0.5, top)
	sh.region_enabled = true
	sh.region_rect = Rect2(0, 0, tex.get_width(), clampf(-top, 1.0, tex.get_height()))
	wall_nodes.append(sh)


# A moving sprite's shadow (hero, NPCs, monsters), copied from it every frame.
func add_actor_shadow(spr: Sprite2D) -> void:
	actor_shadows.append([spr, make_shadow(spr)])


func sync_actor_shadows() -> void:
	if sun == Vector2.ZERO:
		return
	var i := 0
	while i < actor_shadows.size():
		var spr = actor_shadows[i][0]
		var sh: Sprite2D = actor_shadows[i][1]
		if not is_instance_valid(spr) or spr.is_queued_for_deletion():
			sh.queue_free()
			actor_shadows.remove_at(i)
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


# Wall blocks (town wall, hedges, cliffs) cast their box shadows as one mesh:
# each block's footprint joined to its top face moved along the sun.
func build_block_shadows() -> void:
	var polys: Array = shadow_polys.duplicate()
	shadow_polys.clear()
	if sun == Vector2.ZERO:
		return
	# Shadows need no drawing order (all black, faded as one), so group them by
	# texture: same-texture sprites in a row batch into one draw call.
	var still: Array = []
	for c in shadow_root.get_children():
		if c is Sprite2D and wall_nodes.has(c):
			still.append(c)
	still.sort_custom(func(a, b): return a.texture.get_rid().get_id() < b.texture.get_rid().get_id())
	for i in still.size():
		shadow_root.move_child(still[i], i)
	var verts := PackedVector2Array()
	for hull: PackedVector2Array in polys:
		for k in range(1, hull.size() - 2):
			verts.append_array([hull[0], hull[k], hull[k + 1]])
	for w in wall_nodes:
		if not w is WallBlock:
			continue
		var wb: WallBlock = w
		var foot := diamond(grid_to_screen(Vector2(wb.tile)))
		var pts := PackedVector2Array(foot)
		for p in foot:
			pts.append(p + sun * wb.h)
		var hull := Geometry2D.convex_hull(pts)
		for k in range(1, hull.size() - 2):
			verts.append_array([hull[0], hull[k], hull[k + 1]])
	if verts.is_empty():
		return
	var cols := PackedColorArray()
	cols.resize(verts.size())
	cols.fill(shade_colour())
	var mi := MeshInstance2D.new()
	var uvs := PackedVector2Array()
	uvs.resize(verts.size())
	mi.mesh = make_mesh(verts, cols, uvs)
	shadow_root.add_child(mi)
	wall_nodes.append(mi)


# A steady firelight glow (the hearth): the shared additive glow, always on. "at" is the
# flames' grid position; the holder stands in front of the hearth so it draws over its sprite.
func add_fire_glow(fire: Dictionary) -> void:
	var flames: Vector2 = fire["at"]
	var front := grid_to_screen(flames + Vector2(0.75, 0.75))
	var holder := DayNight.build_glow(front - Vector2(0, 2))
	var spr := holder.get_child(0) as Sprite2D
	spr.position = grid_to_screen(flames) - front + Vector2(0, -float(fire["lift"]) - 2.0)
	spr.scale = Vector2.ONE * float(fire.get("size", 1.0))
	spr.modulate = Color(1.0, 0.55, 0.22, 0.55)
	holder.visible = true
	actors.add_child(holder)
	wall_nodes.append(holder)


func build_prop(t: Vector2i, def) -> void:
	var names: Array = def if def is Array else [def]
	var kind: String = names[int(tile_rand(t + Vector2i(3, 9)) * names.size()) % names.size()]
	var list: Array = theme["props"].get(kind, [])
	if list.is_empty():
		return
	var tex: Texture2D = list[int(tile_rand(t) * list.size()) % list.size()]
	var spr := Sprite2D.new()
	spr.texture = tex
	var size := tex.get_size()
	var top_left := Vector2.ZERO
	var anchor = sprite_anchor(tex)
	if kind in ["tree", "pine", "bush"]:      # no two alike
		var k := 0.88 + 0.24 * tile_rand(t + Vector2i(2, 2))
		spr.scale = Vector2(k, k)
	if anchor != null:
		# rendered from a 3D model: exact ground point, real size, lit from one
		# side (so never mirrored)
		spr.centered = false
		spr.offset = -anchor
		top_left = -anchor
		spr.scale /= sprite_scale(tex)
	else:
		spr.offset = Vector2(0, -size.y * 0.5 + PROP_BASE)
		spr.flip_h = tile_rand(t + Vector2i(5, 1)) < 0.5 and kind != "ship"
		top_left = spr.offset - size * 0.5
	spr.position = grid_to_screen(Vector2(t))
	actors.add_child(spr)
	wall_nodes.append(spr)
	props_by_tile[t] = spr
	if size.y * spr.scale.y > 100.0:
		tall_props.append([spr, Rect2(spr.position + top_left * spr.scale, size * spr.scale)])
	if theme["shadow"].has(tex):
		add_rendered_shadow(tex, spr.position, spr.scale.x * sprite_scale(tex))    # true shape, touching its base
	elif kind != "ship":
		add_shadow(spr)


# Bakes the map into a small image for the minimap: one pixel per tile.
func build_minimap() -> void:
	var img := Image.create(map_w, map_h, false, Image.FORMAT_RGBA8)
	img.fill(Color(0, 0, 0, 0))
	var bdefs: Dictionary = map_def.get("blocks", {})
	var rows: Array = map_def["rows"]
	for y in map_h:
		var row: String = rows[y]
		for x in map_w:
			var t := Vector2i(x, y)
			var ch := row[x] if x < row.length() else " "
			var c := Color(0, 0, 0, 0)
			if bdefs.has(ch):
				if ch == "#" and not touches_open(t):
					continue
				c = tex_colour(bdefs[ch].get("top", "")).darkened(0.25)
			elif ground_at(t) >= 0:
				c = tex_colour(ground_name(t))
				if props_by_tile.has(t):
					c = c.darkened(0.45)
			else:
				continue
			c.a = 1.0
			img.set_pixel(x, y, c)
	minimap.tex = ImageTexture.create_from_image(img)
	var k := MINIMAP_SCALE
	minimap.size = Vector2((map_w + map_h) * k, (map_w + map_h) * k * 0.66)
	minimap.position = Vector2(1270 - minimap.size.x, 96)
	minimap.queue_redraw()


func touches_open(t: Vector2i) -> bool:
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			if not is_solid(t + Vector2i(dx, dy)):
				return true
	return false


# Torches go on wall faces that look onto floor, spaced out, on maps with "torch_chance".
func place_torch(t: Vector2i) -> void:
	var chance: float = map_def.get("torch_chance", 0.0)
	if chance <= 0.0 or tile_rand(t + Vector2i(31, 17)) >= chance:
		return
	var faces: Array = []
	if not is_solid(t + Vector2i(0, 1)):
		faces.append([Vector2(-24, 16), Vector2(-0.83, 0.55)])   # left face, looks down-left
	if not is_solid(t + Vector2i(1, 0)):
		faces.append([Vector2(24, 16), Vector2(0.83, 0.55)])     # right face, looks down-right
	if faces.is_empty():
		return
	for other: Dictionary in torches:
		if cheb(other["tile"] - t) < 4:
			return
	var face: Array = faces[0] if faces.size() == 1 or tile_rand(t) < 0.5 else faces[1]
	var torch := Torch.new()
	torch.position = grid_to_screen(Vector2(t)) + face[0]
	torch.outward = face[1]
	torch.phase = tile_rand(t) * TAU
	actors.add_child(torch)
	wall_nodes.append(torch)
	torches.append({"tile": t, "pos": torch.position + Vector2(0, -WALL_H * 0.55 - 20), "phase": torch.phase})


# Timber frame across a doorway: a beam over each 'd' tile, posts where the opening meets wall.
func build_door(t: Vector2i, doors: Dictionary) -> void:
	var wood: Texture2D = ttex("wood")
	var blocks := func(n: Vector2i) -> bool: return is_solid(n) or doors.has(n)
	var axis := Vector2i(1, 0) if blocks.call(t + Vector2i(1, 0)) and blocks.call(t - Vector2i(1, 0)) else Vector2i(0, 1)
	var a := Vector2(t) - Vector2(axis) * 0.5
	var b := Vector2(t) + Vector2(axis) * 0.5
	var beam := DoorBeam.new()
	beam.wood = wood
	beam.position = grid_to_screen(Vector2(t)) + Vector2(0, -2)
	beam.a = grid_to_screen(a) - beam.position
	beam.b = grid_to_screen(b) - beam.position
	beam.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	actors.add_child(beam)
	wall_nodes.append(beam)
	for end: Array in [[a, t - axis], [b, t + axis]]:
		if is_solid(end[1]):
			var post := DoorPost.new()
			post.wood = wood
			post.position = grid_to_screen(end[0])
			post.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
			actors.add_child(post)
			wall_nodes.append(post)


# ---------------------------------------------------------------- npcs

func spawn_npc(kind: String, p: Vector2i, rng: RandomNumberGenerator) -> void:
	var nt: Dictionary = NPC_TYPES[kind]
	var spr := Sprite2D.new()
	spr.visible = false
	spr.scale = Vector2.ONE * float(nt["scale"])
	var tint: Color = nt["tint"]
	if kind == "townsfolk":
		# one rendered townsperson, dyed differently per person
		tint = tint * Color(rng.randf_range(0.75, 1.15), rng.randf_range(0.75, 1.1), rng.randf_range(0.7, 1.1))
	spr.modulate = tint
	var npc_name: String = pick(nt["names"], rng)
	# Use the pre-rendered set if it's there, else fall back to the hero's sprites.
	var set_id: String = nt.get("set", "townsfolk")
	if kind == "townsfolk" and nt.get("women", []).has(npc_name):
		set_id = "townsfolk_f"      # T79: the Fishmonger and the Net Mender are women
	if get_tex(set_id, "Idle", nt.get("face", "180")) == null:
		set_id = "townsfolk"
	actors.add_child(spr)
	add_actor_shadow(spr)
	npcs.append({
		"kind": kind, "name": npc_name, "pos": p, "home": p, "draw": Vector2(p),
		"spr": spr, "face": nt.get("face", ["090", "135", "180", "225"][rng.randi() % 4]), "anim": "Idle",
		"anim_t": rng.randf() * 2.0, "move_t": rng.randf_range(1.0, 5.0), "path": [],
		"busy": false, "victim": null, "hit_done": false, "shot_t": 0.0, "speed": 2.0, "set": set_id,
		"greet": false, "chat_t": rng.randf_range(2.0, Chatter.GAP.y), "life": 1.0e9,
	})


# Villagers walk in twos and threes: 0-2 companions (1 on average) stand next to
# each placed villager and follow them around. Own RNG, so the map's stays stable.
func spawn_group(kind: String, t: Vector2i) -> void:
	var grng := RandomNumberGenerator.new()
	grng.seed = hash(t) + 7
	var leader: Dictionary = npcs[npcs.size() - 1]
	var roll := grng.randf()
	var extra := 0 if roll < Chatter.ALONE else (2 if roll > 1.0 - Chatter.THREES else 1)
	var spots: Array[Vector2i] = [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, 1), Vector2i(-1, -1), Vector2i(1, -1), Vector2i(-1, 1)]
	for d: Vector2i in spots:
		if extra <= 0:
			break
		var q := t + d
		if q.x < 0 or q.y < 0 or q.x >= map_w or q.y >= map_h or not tile_free(q):
			continue
		spawn_npc(kind, q, grng)
		npcs[npcs.size() - 1]["leader"] = leader
		extra -= 1


# Villager whose figure is under the screen point p, or null.
func chat_npc_at(p: Vector2):
	for n: Dictionary in npcs:
		if n["kind"] in Chatter.KINDS:
			if (grid_to_screen(n["draw"]) + Vector2(0, -45)).distance_to(p) < 55.0:
				return n
	return null


func update_npcs(delta: float) -> void:
	chat_quiet -= delta
	for n: Dictionary in npcs:
		var pos: Vector2i = n["pos"]
		if cheb(pos - player) > AI_SLEEP:
			continue
		var nt: Dictionary = NPC_TYPES[n["kind"]]
		n["draw"] = (n["draw"] as Vector2).move_toward(Vector2(pos), delta * float(n["speed"]))
		var a := "Idle"
		var fps := IDLE_FPS
		var loop := true
		if chat_with == n and cheb(pos - player) <= Chatter.TALK_RANGE and chat_ui != null:
			# tapped: they turn to the hero and answer at once
			chat_with = null
			target = player
			var dh: Vector2i = player - pos
			if dh != Vector2i.ZERO:
				var turn := dir_name(Vector2i(signi(dh.x), signi(dh.y)))
				if get_tex(n["set"], "Idle", turn) != null:     # figures rendered one way (the tavern's) stay put
					n["face"] = turn
			(n["path"] as Array).clear()
			n["move_t"] = 3.0
			chat_ui.say(n["name"], Chatter.pick(n["kind"]), nt["col"], n["spr"])
			n["chat_t"] = randf_range(Chatter.GAP.x, Chatter.GAP.y)
			chat_quiet = Chatter.QUIET
		elif n["kind"] in Chatter.KINDS and cheb(pos - player) <= Chatter.RANGE:
			n["chat_t"] -= delta
			if n["chat_t"] <= 0.0 and chat_quiet <= 0.0 and chat_ui != null:
				chat_ui.say(n["name"], Chatter.pick(n["kind"]), nt["col"], n["spr"])
				n["chat_t"] = randf_range(Chatter.GAP.x, Chatter.GAP.y)
				chat_quiet = Chatter.QUIET
		if n["kind"] == "thrall":
			n["life"] -= delta
			if n["life"] <= 0.0 or hero_dead:
				remove_npc(n)
				continue
			var spr_t: Sprite2D = n["spr"]
			spr_t.modulate.a = clampf(n["life"] / 1.5, 0.0, 1.0) * 0.9 + 0.1 if n["life"] < 1.5 else 1.0
			a = update_thrall(n, delta)
			if a == "Attack":
				fps = ATTACK_FPS
				loop = false
			elif a == "Run":
				fps = RUN_FPS
		elif n["kind"] == "sentry":
			n["shot_t"] -= delta
			if not n["busy"] and n["shot_t"] <= 0.0:
				var best = null
				var bd := SENTRY_RANGE + 1
				for m: Dictionary in monsters:
					if m["alive"] and not m["boss"] and not m["dummy"]:
						var d := cheb(m["pos"] - pos)
						if d < bd:
							bd = d
							best = m
				if best != null:
					n["busy"] = true
					n["victim"] = best
					n["hit_done"] = false
					n["anim_t"] = 0.0
					var dv: Vector2i = best["pos"] - pos
					n["face"] = dir_name(Vector2i(signi(dv.x), signi(dv.y)))
			if n["busy"]:
				a = "Attack"
				fps = ATTACK_FPS
				loop = false
		elif nt.get("wild", false):
			a = update_wild(n, delta)
			fps = float(n["w_fps"])
		elif n["greet"]:
			a = "Attack"      # the merchant's beckoning gesture
			fps = IDLE_FPS * 1.5
			loop = false
		elif int(nt["wander"]) > 0:
			var path: Array = n["path"]
			var arrived := (n["draw"] as Vector2).distance_to(Vector2(pos)) < 0.05
			if not path.is_empty():
				a = "Run"
				fps = RUN_FPS * Chatter.WALK_ANIM
				if arrived:
					var next: Vector2i = path[0]
					if tile_free(next):
						path.remove_at(0)
						n["face"] = dir_name(next - pos)
						n["speed"] = Vector2(next - pos).length() / Chatter.STEP_TIME
						n["pos"] = next
					else:
						path.clear()
			elif arrived:
				n["move_t"] -= delta
				if n["move_t"] <= 0.0:
					var r := int(nt["wander"])
					var goal: Vector2i = n["home"] + Vector2i(randi_range(-r, r), randi_range(-r, r))
					n["move_t"] = randf_range(Chatter.PAUSE.x, Chatter.PAUSE.y)
					var ld = n.get("leader")
					if ld != null:
						# companions drift to a spot beside their leader, soon after the leader moves
						var lg: Vector2i = ld["path"].back() if not (ld["path"] as Array).is_empty() else ld["pos"]
						goal = lg + Vector2i(randi_range(-1, 1), randi_range(-1, 1))
						n["move_t"] = randf_range(0.6, 2.0)
						if goal == lg or cheb(lg - pos) <= 2:
							goal = pos      # already beside them: stand and chat
					if not is_solid(goal):
						var p := path_to(pos, goal)
						if p.size() >= 2 and p.size() <= r * 3:
							n["path"] = p.slice(1)
		if a != n["anim"]:
			n["anim"] = a
			n["anim_t"] = 0.0
		n["anim_t"] += delta
		var spr: Sprite2D = n["spr"]
		var prog := show_frame(spr, n["set"], a, n["face"], n["anim_t"], fps, loop)
		var nudge: Vector2 = nt.get("nudge", Vector2.ZERO)
		if nudge != Vector2.ZERO:
			spr.offset += (grid_to_screen(n["draw"] + nudge) - grid_to_screen(n["draw"])) / spr.scale
		if n["greet"] and prog >= 1.0:
			n["greet"] = false
		if n["busy"] and n["kind"] == "thrall":
			var tv = n["victim"]
			if not n["hit_done"] and prog >= 0.5:
				n["hit_done"] = true
				if tv != null and tv["alive"]:
					var r := hero_roll(talents.thrall_mult())
					feedback.flash(tv["spr"], Color(1.2, 1.8, 1.4), monster_tint(tv))
					hurt_monster(tv, r[0], r[1], Color(0.6, 0.95, 0.8))
			if prog >= 1.0:
				n["busy"] = false
				n["victim"] = null
				n["shot_t"] = SENTRY_COOLDOWN
		elif n["busy"]:
			var v = n["victim"]
			if not n["hit_done"] and prog >= 0.5:
				n["hit_done"] = true
				if v != null and v["alive"]:
					bolts.append({"from": grid_to_screen(n["draw"]) + Vector2(0, -60), "to": grid_to_screen(v["draw"]) + Vector2(0, -30), "age": 0.0})
					add_floater(grid_to_screen(Vector2(v["pos"])) + Vector2(0, -100), "-%d" % int(v["hp"]), Color(0.7, 0.85, 1.0))
					v["hp"] = 0
					kill_monster(v, false)
			if prog >= 1.0:
				n["busy"] = false
				n["victim"] = null
				n["shot_t"] = SENTRY_COOLDOWN
		spr.position = grid_to_screen(n["draw"]) + Vector2(0, GROUND_DROP - float(n.get("lift", 0.0)))


# T58: places the map's "wildlife" ({kind: [tiles]}) after everything else, own RNG.
func spawn_wildlife() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 58
	var wl: Dictionary = map_def.get("wildlife", {})
	for kind: String in wl:
		for t: Vector2i in wl[kind]:
			if tile_free(t):
				spawn_npc(kind, t, rng)
				npcs[npcs.size() - 1]["w_t"] = rng.randf_range(0.5, 6.0)


# One step of a wild animal's thinking; returns the animation and sets n["w_fps"].
# States: idle/eat (3-8 s), walk (1-3 tiles, within 4 of home), flee (run from the hero),
# settle (4 s), home (drift back). Rooks fly their flee in a straight line, 30 px up.
func update_wild(n: Dictionary, delta: float) -> String:
	var nt: Dictionary = NPC_TYPES[n["kind"]]
	var pos: Vector2i = n["pos"]
	var st: String = n.get("w_state", "idle")
	var flies: bool = nt.get("flies", false)
	var arrived := (n["draw"] as Vector2).distance_to(Vector2(pos)) < 0.05
	var path: Array = n["path"]
	n["w_fps"] = IDLE_FPS
	var lift: float = n.get("lift", 0.0)
	var want_lift := 30.0 if st == "fly" else 0.0
	n["lift"] = move_toward(lift, want_lift, delta * 120.0)
	# alarm: the hero comes close
	var alert: int = int(nt.get("alert", 4))
	if not hero_dead and st != "flee" and st != "fly" and st != "settle" and cheb(pos - player) <= alert:
		var goal := wild_flee_goal(n, flies)
		if goal != pos:
			if flies:
				n["face"] = dir_name(Vector2i(signi(goal.x - pos.x), signi(goal.y - pos.y)))
				n["pos"] = goal
				n["speed"] = WILD_FLY
				n["w_state"] = "fly"
				return "Run"
			var p := path_to(pos, goal)
			if p.size() >= 2:
				n["path"] = p.slice(1)
				n["w_state"] = "flee"
				st = "flee"
				path = n["path"]
	match st:
		"fly":
			n["speed"] = WILD_FLY
			n["w_fps"] = RUN_FPS
			if arrived:
				n["w_state"] = "settle"
				n["w_t"] = 4.0
			return "Run"
		"flee", "walk", "home":
			var running := st == "flee"
			n["speed"] = WILD_WALK * (2.5 if running else 1.0)
			n["w_fps"] = RUN_FPS if running else RUN_FPS * 0.6
			if arrived:
				if path.is_empty():
					# a run that ended within reach of the hero (cut short, or followed): run on
					if running and not hero_dead and cheb(pos - player) < 6:
						var goal := wild_flee_goal(n, false)
						var pf := path_to(pos, goal) if goal != pos else ([] as Array[Vector2i])
						if pf.size() >= 2:
							n["path"] = pf.slice(1)
							return "Run"
					n["w_state"] = "settle" if running else "idle"
					n["w_t"] = 4.0 if running else randf_range(3.0, 8.0)
					return "Idle"
				var next: Vector2i = path[0]
				if not tile_free(next) and path.size() > 1:
					# another animal stepped into the way: go round it to the same end
					var pr := path_to(pos, path.back())
					path.clear()
					path.append_array(pr.slice(1))
					if not path.is_empty():
						next = path[0]
				if tile_free(next):
					path.remove_at(0)
					n["face"] = dir_name(next - pos)
					n["pos"] = next
				else:
					path.clear()
			return "Run" if running else "Walk"
		"settle":
			n["w_t"] -= delta
			if n["w_t"] <= 0.0:
				var h: Vector2i = n["home"]
				var p2 := path_to(pos, h) if cheb(pos - h) > 2 else ([] as Array[Vector2i])
				if p2.size() >= 2 and p2.size() <= 40:
					n["path"] = p2.slice(1)
					n["w_state"] = "home"
				else:
					n["w_state"] = "idle"
					n["w_t"] = randf_range(3.0, 8.0)
			return "Idle"
		_:   # "idle" or "eat"
			n["w_t"] = float(n.get("w_t", 1.0)) - delta
			if n["w_t"] <= 0.0:
				if randf() < 0.55:
					var r := randi_range(1, 3)
					var goal := pos + Vector2i(randi_range(-r, r), randi_range(-r, r))
					if goal != pos and cheb(goal - (n["home"] as Vector2i)) <= 4 and tile_free(goal):
						var p3 := path_to(pos, goal)
						if p3.size() >= 2 and p3.size() <= 6:
							n["path"] = p3.slice(1)
							n["w_state"] = "walk"
							return "Idle"
				n["w_state"] = "eat" if randf() < 0.5 else "idle"
				n["w_t"] = randf_range(3.0, 8.0)
			return "Eat" if st == "eat" else "Idle"


# A free tile 6-8 tiles from the hero for an animal to run (or fly) to; pos if none.
# One on the far side from the hero, so it never runs at or past them; a cornered animal
# (no far-side tile) takes any.
func wild_flee_goal(n: Dictionary, flies: bool) -> Vector2i:
	var pos: Vector2i = n["pos"]
	var away := Vector2(pos - player)
	var best := pos
	for i in 24:
		var q := pos + Vector2i(randi_range(-9, 9), randi_range(-9, 9))
		var dh := cheb(q - player)
		if dh < 6 or dh > 8 or not tile_free(q):
			continue
		var far_side := Vector2(q - pos).dot(away) > 0.0
		if not far_side and best != pos:
			continue      # a fallback is already found; only a far-side tile beats it
		if not flies:
			var p := path_to(pos, q)
			if p.size() < 2 or p.size() > 18:
				continue
		if far_side:
			return q
		best = q
	return best


# One step of a thrall's thinking: strike a monster beside it, else keep within 2 tiles of the hero.
# Returns the animation to play.
func update_thrall(n: Dictionary, delta: float) -> String:
	var pos: Vector2i = n["pos"]
	n["shot_t"] -= delta
	if n["busy"]:
		return "Attack"
	var arrived := (n["draw"] as Vector2).distance_to(Vector2(pos)) < 0.05
	if arrived and n["shot_t"] <= 0.0:
		var best = null
		var bd := 2
		for m: Dictionary in monsters:
			if m["alive"] and not m["dummy"]:
				var d := cheb(m["pos"] - pos)
				if d < bd:
					bd = d
					best = m
		if best != null:
			n["busy"] = true
			n["victim"] = best
			n["hit_done"] = false
			n["anim_t"] = 0.0
			(n["path"] as Array).clear()
			var dv: Vector2i = best["pos"] - pos
			n["face"] = dir_name(Vector2i(signi(dv.x), signi(dv.y)))
			return "Attack"
	var path: Array = n["path"]
	if arrived:
		if path.is_empty():
			if cheb(player - pos) > 2:
				var goal := player
				var bd := 999
				for dy in range(-1, 2):
					for dx in range(-1, 2):
						var t := player + Vector2i(dx, dy)
						if (dx != 0 or dy != 0) and tile_free(t) and cheb(t - pos) < bd:
							bd = cheb(t - pos)
							goal = t
				if goal != player:
					var p := path_to(pos, goal)
					if p.size() >= 2 and p.size() <= 40:
						path.assign(p.slice(1))
					elif cheb(player - pos) > 12:
						n["pos"] = goal      # lost: step out of the water beside the hero
						n["draw"] = Vector2(goal)
		if not path.is_empty():
			var next: Vector2i = path[0]
			if tile_free(next):
				path.remove_at(0)
				n["face"] = dir_name(next - pos)
				n["speed"] = THRALL_SPEED * Vector2(next - pos).length()
				n["pos"] = next
			else:
				path.clear()
	return "Run" if not (n["draw"] as Vector2).distance_to(Vector2(n["pos"])) < 0.05 or not path.is_empty() else "Idle"


# Finds each building (connected tiles of a "buildings" char) and, if its sprite
# exists, draws it as SLICE_W-wide columns. Each column sorts at the point where it
# meets the footprint's front edge, so actors beside any wall sort correctly.
# Returns the tiles it covered, so no blocks are built there.
func place_buildings(chars: Array[String]) -> Dictionary:
	var covered := {}
	for g: Dictionary in tile_groups(chars, map_def.get("buildings", {})):
		var r: Rect2i = g["rect"]
		var stem := "bld_%d_%d" % [r.position.x, r.position.y]
		var tex := ttex(stem)
		if tex == null:
			continue
		for t: Vector2i in g["tiles"]:
			covered[t] = true
		var ba = Props.ANCHORS.get("%s/%s" % [theme["id"], stem])      # stored scale > 1: see add_building
		if ba != null:
			add_building(r, tex, Vector2(ba[0], ba[1]), float(ba[2]), g["tiles"])
		else:
			add_building(r, tex, null, 1.0, g["tiles"])
		var la = Props.ANCHORS.get("%s/lantern_%d_%d" % [theme["id"], r.position.x, r.position.y])
		if la != null and ba != null:
			# T90: the door lantern's glass, lit at night: its screen point is the footprint centre's plus the anchors' difference
			var centre_s := grid_to_screen(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5)
			var glass := centre_s + (Vector2(la[0], la[1]) - Vector2(ba[0], ba[1])) / float(ba[2])
			door_lamps.append(glass)
			var dglow := DayNight.build_glow(glass + Vector2(0, DayNight.LANTERN_HEIGHT), Vector2.ZERO)
			actors.add_child(dglow)
			wall_nodes.append(dglow)
			lamp_glows.append(dglow)
		# its ground shadow, rendered with it on a larger canvas (tools/render_buildings.py)
		var sh := try_tex("%sbldshadow_%d_%d.png" % [theme["dir"], r.position.x, r.position.y])
		var a = Props.ANCHORS.get("%s/bldshadow_%d_%d" % [theme["id"], r.position.x, r.position.y])
		if sh != null and a != null:
			var centre := grid_to_screen(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5)
			add_ground_shadow(sh, centre, Vector2(a[0], a[1]), 1.0 / float(a[2]))
		else:
			add_building_shadow(r, tex)
	return covered


# Multi-tile props ("structures" in the map): connected tiles of one character
# form one object, e.g. a market stall three tiles long. Its sprite is
# prop_<kind><w>x<d>_<n>.png for that footprint, drawn like a building (in
# depth-sorted columns) so characters pass correctly in front of and behind it.
func place_structures(chars: Array[String]) -> void:
	for g: Dictionary in tile_groups(chars, map_def.get("structures", {})):
		var r: Rect2i = g["rect"]
		var list: Array = theme["props"].get("%s%dx%d" % [g["kind"], r.size.x, r.size.y], [])
		if list.is_empty():
			continue
		var tex: Texture2D = list[int(tile_rand(r.position) * list.size()) % list.size()]
		var anchor = sprite_anchor(tex)
		if anchor == null:
			continue
		add_building(r, tex, anchor, sprite_scale(tex))
		if theme["shadow"].has(tex):
			add_rendered_shadow(tex, grid_to_screen(Vector2(r.position) + Vector2(r.size - Vector2i.ONE) * 0.5))


# Groups of connected tiles whose character is in defs (char -> kind):
# [{"kind", "tiles": [Vector2i], "rect": Rect2i}].
func tile_groups(chars: Array[String], defs: Dictionary) -> Array:
	var out := []
	if defs.is_empty():
		return out
	var seen := {}
	for y in map_h:
		for x in map_w:
			var ch: String = chars[y * map_w + x]
			if not defs.has(ch) or seen.has(Vector2i(x, y)):
				continue
			var kind: String = defs[ch]
			var tiles: Array[Vector2i] = []
			var stack: Array[Vector2i] = [Vector2i(x, y)]
			seen[Vector2i(x, y)] = true
			while not stack.is_empty():
				var t: Vector2i = stack.pop_back()
				tiles.append(t)
				for n in [t + Vector2i(1, 0), t - Vector2i(1, 0), t + Vector2i(0, 1), t - Vector2i(0, 1)]:
					if n.x >= 0 and n.y >= 0 and n.x < map_w and n.y < map_h and not seen.has(n):
						var nc: String = chars[n.y * map_w + n.x]
						if defs.has(nc) and defs[nc] == kind:
							seen[n] = true
							stack.append(n)
			var r := Rect2i(tiles[0], Vector2i.ONE)
			for t in tiles:
				r = r.expand(t).expand(t + Vector2i.ONE)
			out.append({"kind": kind, "tiles": tiles, "rect": r})
	return out


# anchor: the pixel of tex at the centre of the footprint, on the ground
# (default: where tools/render_buildings.py puts it).
# stored_scale s: the texture is s times the screen size (drawn at 1/s); anchor_px is in texture px.
# tiles: the footprint's own tiles (place_buildings). One that doesn't fill its rectangle (T89's L-shaped
# townhouses) sorts each slice by the front edge of its own tiles there, not the rectangle's.
func add_building(r: Rect2i, tex: Texture2D, anchor_px = null, stored_scale := 1.0, tiles: Array = []) -> void:
	var x0 := r.position.x
	var y0 := r.position.y
	var x1 := r.end.x - 1
	var y1 := r.end.y - 1
	var w := r.size.x
	var d := r.size.y
	var centre := grid_to_screen(Vector2((x0 + x1) * 0.5, (y0 + y1) * 0.5))
	var anchor := Vector2(tex.get_width() * 0.5, tex.get_height() - BLD_BOTTOM - 16 * (w + d))
	if anchor_px != null:
		anchor = anchor_px
	var inv := 1.0 / stored_scale
	var origin := centre - anchor * inv        # world position of the image's top-left (screen px)
	# The footprint's front edge: left corner -> bottom corner -> right corner.
	var lc := grid_to_screen(Vector2(x0 - 0.5, y1 + 0.5))
	var bc := grid_to_screen(Vector2(x1 + 0.5, y1 + 0.5))
	var rc := grid_to_screen(Vector2(x1 + 0.5, y0 - 0.5))
	var own: Array = tiles if tiles.size() < w * d else []     # empty for a rectangle: it sorts as before
	var edge := func(sx: float) -> float:
		if sx <= lc.x:
			return lc.y
		if not own.is_empty() and sx < rc.x:
			return tiles_front(own, sx)
		if sx <= bc.x:
			return lerpf(lc.y, bc.y, (sx - lc.x) / (bc.x - lc.x))
		if sx <= rc.x:
			return lerpf(bc.y, rc.y, (sx - bc.x) / (rc.x - bc.x))
		return rc.y
	var slices: Array = []
	var step := roundi(SLICE_W * stored_scale)       # texture px per slice: SLICE_W screen px
	for tx in range(0, tex.get_width(), step):
		var sx := tx * inv
		var spr := Sprite2D.new()
		spr.texture = tex
		spr.centered = false
		spr.region_enabled = true
		spr.region_rect = Rect2(tx, 0, mini(step, tex.get_width() - tx), tex.get_height())
		spr.scale = Vector2.ONE * inv
		var cx := origin.x + sx + SLICE_W * 0.5
		spr.position = Vector2(cx, edge.call(cx) - 1.0)
		spr.offset = (Vector2(origin.x + sx, origin.y) - spr.position) / inv
		actors.add_child(spr)
		wall_nodes.append(spr)
		slices.append(spr)
	buildings.append({"rect": r, "slices": slices, "top": origin.y, "tiles": own})


# The front edge of a footprint that isn't a rectangle at screen x: the lowest point there of its tiles' diamonds.
func tiles_front(tiles: Array, sx: float) -> float:
	var y := -INF
	for t: Vector2i in tiles:
		var c := grid_to_screen(Vector2(t))
		var dx := absf(sx - c.x)
		if dx <= TILE_W * 0.5:
			y = maxf(y, c.y + TILE_H * 0.5 * (1.0 - dx / (TILE_W * 0.5)))
	return y


# Stand-in shadow for a building with no rendered one: its footprint, eaves and
# roof top laid over along the sun, as one solid shape.
func add_building_shadow(r: Rect2i, tex: Texture2D) -> void:
	if sun == Vector2.ZERO:
		return
	var x1 := r.end.x - 1
	var y1 := r.end.y - 1
	var tc := grid_to_screen(Vector2(r.position.x - 0.5, r.position.y - 0.5))
	var lc := grid_to_screen(Vector2(r.position.x - 0.5, y1 + 0.5))
	var bc := grid_to_screen(Vector2(x1 + 0.5, y1 + 0.5))
	var rc := grid_to_screen(Vector2(x1 + 0.5, r.position.y - 0.5))
	var tall := maxf(40.0, tex.get_height() - BLD_BOTTOM - 32.0 * (r.size.x + r.size.y))
	var foot := PackedVector2Array([tc, rc, bc, lc])
	var mid := (tc + bc) * 0.5
	var pts := PackedVector2Array(foot)
	for p in foot:
		pts.append(p + sun * tall * 0.55)                          # eaves
		pts.append(mid + (p - mid) * 0.35 + sun * tall * 0.95)     # roof top
	shadow_polys.append(Geometry2D.convex_hull(pts))


# The shadow sprite rendered with prop texture tex (shadow_<kind>_<n>.png; its
# anchor and stored scale are in data/props.gd), under a prop standing at pos.
func add_rendered_shadow(tex: Texture2D, pos: Vector2, prop_scale := 1.0) -> void:
	var stem: String = theme["stem"][tex]
	var a = Props.ANCHORS.get("%s/shadow_%s" % [theme["id"], stem.substr(5)])
	if a != null:
		add_ground_shadow(theme["shadow"][tex], pos, Vector2(a[0], a[1]), prop_scale / float(a[2]))


# A rendered ground shadow (black, alpha = darkness) in the shadow layer.
# anchor_px: the pixel of tex that sits on pos; scale: screen px per texture px.
func add_ground_shadow(tex: Texture2D, pos: Vector2, anchor_px: Vector2, scale_k := 1.0) -> void:
	if sun == Vector2.ZERO:
		return
	var sh := Sprite2D.new()
	sh.texture = tex
	sh.centered = false
	sh.offset = -anchor_px
	sh.scale = Vector2(scale_k, scale_k)
	sh.position = pos
	sh.modulate = Color(shadow_tint.r, shadow_tint.g, shadow_tint.b)
	shadow_root.add_child(sh)
	wall_nodes.append(sh)


# Props and building columns in front of the hero get a soft round window
# (see_through.gdshader) centred on the hero, so the hero stays visible.
func update_prop_fade() -> void:
	for spr: Sprite2D in faded:
		if is_instance_valid(spr):
			spr.material = null
	faded.clear()
	if see_through_mat == null:
		see_through_mat = ShaderMaterial.new()
		see_through_mat.shader = SeeThroughShader
		see_through_mat.set_shader_parameter("outer", SEE_THROUGH_R)
	var hc := grid_to_screen(draw_grid)
	see_through_mat.set_shader_parameter("centre", hc + Vector2(0, GROUND_DROP - 44))
	var feet := hc.y + GROUND_DROP
	var body := hc + Vector2(0, GROUND_DROP - 44)
	var view := Rect2(camera.position - Vector2(800, 520), Vector2(1600, 1040))
	for tp: Array in tall_props:
		var rect: Rect2 = tp[1]
		if not rect.intersects(view):
			continue
		var spr: Sprite2D = tp[0]
		# in front of the hero and over them: the round window
		if spr.position.y > feet and rect.grow(SEE_THROUGH_R * 0.5).has_point(body):
			spr.material = see_through_mat
			faded.append(spr)
	# Building columns in front of the hero (sorted after them, covering them).
	for b: Dictionary in buildings:
		var r: Rect2i = b["rect"]
		if player.x > r.end.x + 1 or player.y > r.end.y + 1 or player.x < r.position.x - 12 or player.y < r.position.y - 12:
			continue
		if b["top"] >= feet - 60:
			continue
		# if any column near the hero covers them, the whole circle goes see-through
		# (columns behind the hero too), so the window is never cut off at a corner
		var near: Array = []
		var covers := false
		# T89: round a footprint that isn't a rectangle only the columns over the hero's body count, so a hero in
		# an L's notch (in front of both inner walls) gets no window from the wing's front further along
		var over := SEE_THROUGH_R + SLICE_W if (b.get("tiles", []) as Array).is_empty() else SLICE_W * 0.5 + 24.0
		for spr: Sprite2D in b["slices"]:
			var dx := absf(spr.position.x - hc.x)
			if dx < SEE_THROUGH_R + SLICE_W:
				near.append(spr)
				covers = covers or (spr.position.y > feet and dx < over)
		if covers:
			for spr: Sprite2D in near:
				spr.material = see_through_mat
				faded.append(spr)


func spawn_monster(type_id: String, p: Vector2i, summoned := false, appear := false, force_elite := false) -> Dictionary:
	var mt: Dictionary = MonsterTypes.TYPES[type_id]
	var spr := Sprite2D.new()
	spr.visible = false
	spr.scale = Vector2.ONE * float(mt["scale"])
	spr.modulate = mt["tint"]
	actors.add_child(spr)
	add_actor_shadow(spr)
	var m := {
		"type": type_id, "boss": mt.get("boss", false), "summoned": summoned,
		"pos": p, "home": p, "hp": int(mt["hp"]), "alive": true, "remove": false,
		"move_t": 0.0, "atk_t": 0.0, "respawn_t": 0.0, "corpse_t": 0.0,
		"draw": Vector2(p), "speed": 1.0 / float(mt["move"]),
		"spr": spr, "face": "180", "anim": "Idle", "anim_t": 0.0,
		"biting": false, "bite_done": false, "tell_t": 0.0, "engaged": false, "appearing": appear,
		"cast": null, "cast_cd": BOSS_FIRST_CAST, "next_cast": "slam",
		"called_cubs": false, "enraged": false,
		"elite": false, "maxhp": int(mt["hp"]), "scale": float(mt["scale"]),
		"tint": mt["tint"], "dmg_mult": 1.0, "xp_mult": 1,
		"dummy": map_def.get("dummy", false),
	}
	if not summoned:
		roll_elite(m, force_elite)
	monsters.append(m)
	return m


# Makes an ordinary monster an elite (see MonsterTypes.ELITE), or back to normal.
func roll_elite(m: Dictionary, force := false) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	var E: Dictionary = MonsterTypes.ELITE
	var ok: bool = not m["boss"] and not m["summoned"] and not m["dummy"] and cheb(m["home"] - markers.get("S", Vector2i(-999, -999))) >= int(E["min_town"])
	var elite: bool = force or (ok and randf() < float(E["chance"]))
	m["elite"] = elite
	m["maxhp"] = int(round(int(mt["hp"]) * (float(E["hp"]) if elite else 1.0)))
	m["hp"] = m["maxhp"]
	m["scale"] = float(mt["scale"]) * (float(E["scale"]) if elite else 1.0)
	m["tint"] = (mt["tint"] * E["tint"]) if elite else mt["tint"]
	m["dmg_mult"] = float(E["dmg"]) if elite else 1.0
	m["xp_mult"] = int(E["xp"]) if elite else 1
	var spr: Sprite2D = m["spr"]
	spr.scale = Vector2.ONE * float(m["scale"])
	spr.modulate = m["tint"]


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
			shop_ui.visible = false
			quest_ui.close()
			bag_ui.visible = false
			talent_ui.close()
			return
	if event is InputEventMouseButton and event.pressed and not hero_dead:
		var p := get_global_mouse_position()
		attack_target = null
		chat_with = null
		trade_with = shop_npc_at(p)
		if trade_with != null:
			target = trade_with["pos"]
			return
		quest_with = quest_npc_at(p)
		if quest_with != null:
			target = quest_with["pos"]
			return
		chat_with = chat_npc_at(p)
		if chat_with != null:
			if cheb(chat_with["pos"] - player) > Chatter.TALK_RANGE:
				target = chat_with["pos"]
			return
		var best := INF
		for m: Dictionary in monsters:
			if not m["alive"]:
				continue
			var sc: float = m["scale"]
			var c := grid_to_screen(m["draw"]) + Vector2(0, -40 * sc)
			var d := c.distance_to(p)
			if d < 55.0 * sc and d < best:
				best = d
				attack_target = m
		if attack_target != null:
			var tm: Dictionary = attack_target
			target = tm["pos"]
		else:
			var t := screen_to_grid(p)
			target = Vector2i(clampi(t.x, 0, map_w - 1), clampi(t.y, 0, map_h - 1))


func drink_potion() -> void:
	if hero_dead or inv.potions <= 0 or potion_cd > 0.0 or hero_hp >= max_hp():
		return
	inv.use_potion()
	potion_cd = POTION_COOLDOWN
	var healed := mini(POTION_HEAL, max_hp() - hero_hp)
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
	var tw := create_tween()
	tw.tween_property(self, "draw_grid", Vector2(player), STEP_TIME)
	tw.finished.connect(func(): moving = false)


func check_portal() -> void:
	for p: Dictionary in portals:
		if p["tile"] == player and (cleared or not p.get("needs_clear", false)):
			sound.play("door")
			load_map(p["to"], p["at"])
			return


func decide_hero_action() -> void:
	if attack_target != null:
		var m: Dictionary = attack_target
		if not m["alive"]:
			attack_target = null
			target = player
			return
		var d: Vector2i = m["pos"] - player
		if cheb(d) <= 1:
			facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
			attacking = true
			sound.play("swing")
			attack_hit_done = false
			anim_time = 0.0
			return
		target = m["pos"]
	elif trade_with != null:
		var tw: Dictionary = trade_with
		if cheb(tw["pos"] - player) <= TRADE_RANGE:
			trade_with = null
			target = player
			open_shop(tw)
			return
		target = tw["pos"]
		var route := path_to(player, target)
		if route.size() < 2 or not tile_free(route[1]):
			trade_with = null      # can't get there
			target = player
			return
	elif quest_with != null:
		var qw: Dictionary = quest_with
		if cheb(qw["pos"] - player) <= TRADE_RANGE:
			quest_with = null
			target = player
			talk_to_giver(qw)
			return
		target = qw["pos"]
		var qroute := path_to(player, target)
		if qroute.size() < 2 or not tile_free(qroute[1]):
			quest_with = null
			target = player
			return
	pick_up_at(player, false)   # gold is picked up just by walking over it
	if player == target:
		if last_pickup_tile != player:
			last_pickup_tile = player
			pick_up_at(player, true)
		check_portal()
		return
	var path := path_to(player, target)
	if path.size() >= 2 and tile_free(path[1]):
		start_step(path[1] - player)
	else:
		target = player


# The tint a monster should rest at (elite tint, boss enrage glow).
func monster_tint(m: Dictionary) -> Color:
	if m.get("enraged", false):
		return Color(1.4, 0.55, 0.25)
	return m["tint"]


func hero_hit_monster() -> void:
	if attack_target == null:
		return
	var m: Dictionary = attack_target
	if not m["alive"]:
		return
	var r := hero_roll(float(class_data()["dmg_mult"]))
	if int(r[0]) > 0:
		sound.play("hit")
	feedback.flash(m["spr"], Color(1.8, 1.8, 1.8), monster_tint(m))
	hurt_monster(m, r[0], r[1])


# Damage roll for a hit worth `mult` of a normal one; returns [dmg, crit].
func hero_roll(mult: float) -> Array:
	var bd: Vector2i = inv.bonus_dmg()
	var dmg := randi_range(HERO_DMG_MIN + bd.x + (inv.level_dmg() + talents.bonus_dmg()), HERO_DMG_MAX + bd.y + (inv.level_dmg() + talents.bonus_dmg()))
	dmg = maxi(1, roundi(dmg * mult))
	var crit := randf() < talents.crit_chance()
	if crit:
		dmg *= 2
	return [dmg, crit]


func hurt_monster(m: Dictionary, dmg: int, crit: bool, col := Color(1.0, 0.9, 0.3), pop := false) -> void:
	if not m["alive"]:
		return
	m["hp"] -= dmg
	m["engaged"] = true
	add_floater(grid_to_screen(Vector2(m["pos"])) + Vector2(0, -100), "-%d%s" % [dmg, "!" if crit else ""],
		Color(1.0, 0.55, 0.2) if crit else col, pop or crit)
	if m["hp"] <= 0:
		kill_monster(m)
		if attack_target == m:
			attack_target = null
			target = player


func use_ability(id: String) -> bool:
	if hero_dead:
		return false
	var cost: int = abilities.mana_cost(id)
	if abilities.can_use(id) and hero_mp < cost:
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "Not enough mana", Color(0.45, 0.65, 1.0))
		return false
	var hits: Array = abilities.use(id, player, monsters, attack_target)
	if hits.is_empty():
		return false
	hero_mp -= cost
	# kill power (T46): the marked ability gets +10% a stack; at the maximum it is empowered
	var is_marked: bool = id == talents.marked_id()
	var pmax: int = int(class_data()["power_max"])
	var empowered: bool = is_marked and abilities.power >= pmax
	var pf: float = abilities.power_factor(abilities.power, empowered) if is_marked else 1.0
	if empowered:
		abilities.power = 0
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -180), "%s!" % class_data()["power"], Color(1.0, 0.85, 0.2), true)
		if hud != null:
			hud.flash_ring(id)
	sound.play("cast")
	hero_cast(id, hits)
	if id == "iron_skin":
		abilities.skin_t *= pf
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "Iron Skin", Color(0.7, 0.8, 0.95))
		if talents.unbroken():
			var heal := int(max_hp() * float(talents.Data.find("unbroken")["heal"]) * pf)
			hero_hp = mini(max_hp(), hero_hp + heal)
			add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -160), "+%d" % heal, Color(0.4, 1.0, 0.4))
		return true
	if id == "ash_ward":
		abilities.ward_t *= pf
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "Ash Ward", Color(0.8, 0.6, 0.4))
		return true
	if id == "brine_mend":
		abilities.mend_t *= pf
		mend_left = max_hp() * float(talents.Data.find("brine_mend")["heal"]) * pf
		mend_rate = mend_left / abilities.mend_t
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "Brine Mend", Color(0.6, 0.9, 0.8))
		return true
	if id == "bind_drowned":
		bind_thralls()
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -140), "Bind the Drowned", Color(0.6, 0.95, 0.8))
		return true
	if id == "salt_charm":
		bolts.append({"from": grid_to_screen(Vector2(player)) + Vector2(0, -60), "to": grid_to_screen(Vector2(hits[0]["m"]["pos"])) + Vector2(0, -30), "age": 0.0, "col": Color(0.92, 0.95, 0.9)})
	if id == "flashfire":
		fire_rings.append({"age": 0.0, "range": talents.flash_range()})
	if id == "shoulder_rush":
		rush_to(hits[0]["m"])
	for h: Dictionary in hits:
		var m: Dictionary = h["m"]
		if id == "shoulder_rush":
			m["stun_t"] = float(talents.Data.find("shoulder_rush")["stun"])
		var r := hero_roll(h["mult"] * pf)
		var flash := Color(1.6, 0.8, 0.3) if id in ["firebolt", "flashfire"] else Color(1.8, 1.8, 1.8)
		feedback.flash(m["spr"], flash, monster_tint(m))
		hurt_monster(m, r[0], r[1], Color(1.0, 0.6, 0.2) if id in ["firebolt", "flashfire"] else Color(1.0, 1.0, 1.0), true)
		if id == "salt_charm" and talents.marsh_rot() and m["alive"]:
			var rd: Dictionary = talents.Data.find("marsh_rot")
			m["rot_t"] = float(rd["rot_time"])
			m["rot_dps"] = r[0] * float(rd["rot"]) / float(rd["rot_time"])
	return true


# T51 Bind the Drowned: raises thralls beside the hero (one, or two with Two Bound); a new binding
# replaces the oldest when all slots are taken.
# T78: a spell plays Cast facing its target; an ability with "clip" in data/talents.gd plays that clip.
func hero_cast(id: String, hits: Array) -> void:
	if hero_dead:
		return
	var h0 = hits[0]
	if h0 is Dictionary and h0.has("m") and h0["m"] is Dictionary and h0["m"].has("pos"):
		var d: Vector2i = h0["m"]["pos"] - player
		if d != Vector2i.ZERO:
			facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
	var td = talents.Data.find(id)
	cast_clip = str(td.get("clip", "Cast")) if td is Dictionary else "Cast"
	cast_t = (19.0 / ATTACK_FPS) if cast_clip == "Attack" else (7.0 / CAST_FPS)
	anim = ""    # restart the clip even when it is already showing
	hit_t = 0.0


func bind_thralls() -> void:
	var want: int = talents.thrall_count()
	var spots: Array[Vector2i] = []
	for r in range(1, 4):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				var t := player + Vector2i(dx, dy)
				if maxi(absi(dx), absi(dy)) == r and tile_free(t):
					spots.append(t)
	var made := 0
	while made < want:
		var mine := npcs.filter(func(n): return n["kind"] == "thrall")
		if mine.size() >= want:
			remove_npc(mine[0])
		if spots.is_empty():
			break
		var rng := RandomNumberGenerator.new()
		rng.randomize()
		spawn_npc("thrall", spots.pop_front(), rng)
		var th: Dictionary = npcs[npcs.size() - 1]
		th["life"] = talents.thrall_time()
		th["shot_t"] = 0.5
		th["face"] = "180"
		made += 1


func remove_npc(n: Dictionary) -> void:
	(n["spr"] as Node).queue_free()
	npcs.erase(n)


func clear_thralls() -> void:
	for n in npcs.filter(func(x): return x["kind"] == "thrall"):
		remove_npc(n)


# Shoulder Rush: the hero slides to the free tile next to the foe over 0.15 s.
func rush_to(m: Dictionary) -> void:
	var best := player
	var bd := 999
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var t: Vector2i = m["pos"] + Vector2i(dx, dy)
			if (dx != 0 or dy != 0) and tile_free(t):
				var d := maxi(absi(t.x - player.x), absi(t.y - player.y))
				if d < bd:
					bd = d
					best = t
	if best == player:
		return
	player = best
	target = player
	moving = false
	var tw := create_tween()
	tw.tween_property(self, "draw_grid", Vector2(player), 0.15)


func rebuild_ability_row() -> void:
	if hud != null:
		hud.rebuild_skills()


func refresh_hero_look() -> void:
	hero_body_set = HeroLook.body_set(inv)
	hero_weapon_set = HeroLook.weapon_set(inv)


func hero_rest_tint() -> Color:
	return Color(0.65, 0.72, 0.85) if abilities.skin_active() else Color.WHITE


func damage_hero(dmg: int, col: Color) -> void:
	if hero_dead or god_mode:
		return
	if abilities.skin_active():
		dmg = maxi(1, roundi(dmg * float(talents.Data.find("iron_skin")["taken"])))
	if abilities.mend_active() and talents.salt_circle():
		dmg = maxi(1, roundi(dmg * float(talents.Data.find("salt_circle")["taken"])))
	if abilities.ward_active() and hero_mp > 0:
		var half := dmg / 2
		var paid := mini(half, hero_mp / int(talents.Data.find("ash_ward")["per_mana"]))
		if paid > 0:
			hero_mp -= paid * int(talents.Data.find("ash_ward")["per_mana"])
			dmg -= paid
		else:
			paid = 0
	hero_hp -= dmg
	if hero_hp > 0 and not attacking and cast_t <= 0.0 and not moving:
		hit_t = 5.0 / HIT_FPS     # T78: a hit on a standing hero plays Hit once
		anim = ""
	sound.play("hero_hurt")
	since_hit = 0.0
	add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -120), "-%d" % dmg, col)
	feedback.flash(hero, Color(1.8, 0.4, 0.4), hero_rest_tint())
	if hero_hp <= 0:
		hero_hp = 0
		hero_dead = true
		clear_thralls()
		dead_time = 0.0
		attacking = false
		attack_target = null
		target = player
		anim_time = 0.0


func respawn_hero() -> void:
	hero_dead = false
	abilities.clear()
	hero_hp = max_hp()
	hero_mp = max_mp()
	refill_potions()
	player = markers["S"]
	target = player
	draw_grid = Vector2(player)
	moving = false
	anim_time = 0.0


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
	hit_t = maxf(0.0, hit_t - delta)
	if hero_dead:
		cast_t = 0.0
		hit_t = 0.0
	if anim_name != anim:
		anim = anim_name
		anim_time = 0.0
	anim_time += delta
	var fps := IDLE_FPS
	if anim == "Run":
		fps = RUN_FPS
	elif anim == "Attack":
		fps = ATTACK_FPS
	elif anim == "Death":
		fps = DEATH_FPS
	elif anim == "Cast":
		fps = CAST_FPS
	elif anim == "Hit":
		fps = HIT_FPS
	var loop := anim == "Idle" or anim == "Run"
	var prog := show_frame(hero, hero_body_set, anim, facing, anim_time, fps, loop)
	if hero_weapon_set != "" and hero.visible:
		show_frame(hero_weapon, hero_weapon_set, anim, facing, anim_time, fps, loop)
	else:
		hero_weapon.visible = false
	if anim == "Attack":
		if not attack_hit_done and prog >= 0.5:
			attack_hit_done = true
			hero_hit_monster()
		if prog >= 1.0:
			attacking = false
	hero.position = grid_to_screen(draw_grid) + Vector2(0, GROUND_DROP)


# ---------------------------------------------------------------- monsters

func kill_monster(m: Dictionary, loot := true) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	sound.play("death_" + str(m["type"]), m["pos"])
	m["alive"] = false
	if loot and not hero_dead:
		abilities.add_power(int(class_data()["power_max"]))
	m["biting"] = false
	m["cast"] = null
	m["engaged"] = false
	m["respawn_t"] = float(mt["respawn"])
	m["corpse_t"] = CORPSE_TIME
	if is_same(attack_target, m):
		attack_target = null
		target = player
	if loot:
		drop_loot(m)
		quest_event("kill", m["type"])
		if m["boss"]:
			quest_event("boss", m["type"])
		var base_xp := int(mt.get("xp", int(mt["hp"]) / 2))
		var xp_gain := maxi(1, roundi(base_xp * Inventory.xp_factor(inv.level, int(mt["level"]))))
		var gained := inv.add_xp(xp_gain * int(m["xp_mult"]))
		if gained > 0:
			hero_hp = max_hp()
			hero_mp = max_mp()
			show_banner("Level %d! +1 talent point" % inv.level)
			add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -120), "LEVEL UP", Color(1.0, 0.85, 0.2))
			sound.play("level_up")
	if m["boss"]:
		cleared = true
		show_banner("%s has fallen! A way out opens." % mt["name"].get_slice(",", 0))


# ---------------------------------------------------------------- loot

func refill_potions() -> void:
	if inv.potions < POTIONS_MAX or inv.tonics < Inventory.TONIC_MAX:
		inv.potions = maxi(inv.potions, POTIONS_MAX)
		inv.tonics = maxi(inv.tonics, Inventory.TONIC_MAX)
		inv.save()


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
			drops.append({"id": pool[randi() % pool.size()], "gold": 0})
	if m["elite"]:
		var order: Array = ["common", "magic", "rare"]
		var low := 2
		for e: Dictionary in Items.LOOT.get(m["type"], []):
			if e.has("one_of"):
				for id: String in e["one_of"]:
					low = mini(low, order.find(Items.ITEMS[id]["rarity"]))
		var tier: String = order[mini(low + 1, 2)]
		var pool: Array = []
		for id: String in Items.ITEMS:
			if Items.ITEMS[id]["rarity"] == tier and Items.ITEMS[id]["slot"] not in ["potion", "tonic"]:
				pool.append(id)
		if not pool.is_empty():
			drops.append({"id": pool[randi() % pool.size()], "gold": 0})
	var spots := drop_spots(m["pos"], drops.size())
	for i in drops.size():
		var d: Dictionary = drops[i]
		d["tile"] = spots[i]
		d["age"] = 0.0
		ground_items.append(d)


# Free floor tiles near centre, closest first, one item per tile where possible.
func drop_spots(centre: Vector2i, n: int) -> Array[Vector2i]:
	var out: Array[Vector2i] = []
	for r in range(0, 4):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if out.size() >= n or maxi(absi(dx), absi(dy)) != r:
					continue
				var t := centre + Vector2i(dx, dy)
				if is_solid(t) or t == player or t in out or item_at(t):
					continue
				out.append(t)
	while out.size() < n:
		out.append(centre)
	return out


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
	for i in range(ground_items.size() - 1, -1, -1):
		var gi: Dictionary = ground_items[i]
		if gi["tile"] != t:
			continue
		if gi["id"] == "gold":
			inv.add_gold(gi["gold"])
			sound.play("coins")
			add_floater(above + Vector2(0, -26 * shown), "+%d gold" % gi["gold"], Color(1.0, 0.82, 0.35))
		elif not everything:
			continue
		elif inv.add(gi["id"]):
			sound.play("pickup")
			add_floater(above + Vector2(-40, -26 * shown), Inventory.info(gi["id"])["name"], Inventory.rarity_color(gi["id"]))
		else:
			add_floater(above + Vector2(0, -26 * shown), "Bag full", Color(1.0, 0.5, 0.4))
			shown += 1
			continue
		ground_items.remove_at(i)
		shown += 1


func revive_monster(m: Dictionary) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	m["alive"] = true
	m["rot_t"] = 0.0
	roll_elite(m)
	m["pos"] = m["home"]
	m["draw"] = Vector2(m["home"])
	m["biting"] = false
	m["tell_t"] = 0.0
	m["atk_t"] = 1.0
	m["appearing"] = true


# Gives up the chase: walk home and heal up. Bosses also reset their fight.
func disengage(m: Dictionary) -> void:
	m["engaged"] = false
	m["hp"] = m["maxhp"]
	if m["boss"]:
		m["cast"] = null
		m["cast_cd"] = BOSS_FIRST_CAST
		m["next_cast"] = "slam"
		m["called_cubs"] = false
		m["enraged"] = false
		(m["spr"] as Sprite2D).modulate = MonsterTypes.TYPES[m["type"]]["tint"]
		for c: Dictionary in monsters:
			if c["summoned"]:
				c["remove"] = true


# Starts the wind-up before a bite; the bite itself lands in resolve_tell.
func start_tell(m: Dictionary, d: Vector2i) -> void:
	var T: Dictionary = MonsterTypes.TELL
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	var time := float(mt.get("tell", T["boss_time"] if m["boss"] else T["time"]))
	m["tell_t"] = time
	m["biting"] = true
	m["bite_done"] = true   # the animation plays from the wind-up; the bite comes at its end
	m["anim_t"] = 0.0
	m["face"] = dir_name(Vector2i(signi(d.x), signi(d.y)))
	feedback.tell(m["spr"], T["col"], float(m["scale"]) * float(T["scale"]), time, monster_tint(m), float(m["scale"]))


func resolve_tell(m: Dictionary) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	m["atk_t"] = float(mt["attack"]) * (BOSS_ENRAGE_SPEED if m["enraged"] else 1.0)
	if not hero_dead and cheb(player - m["pos"]) <= 1:
		monster_bite(m)
	elif not hero_dead:
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -100), "miss", Color(0.7, 0.7, 0.7))


func monster_bite(m: Dictionary) -> void:
	if hero_dead or cheb(player - m["pos"]) > 1:
		return
	var dmg: Array = MonsterTypes.TYPES[m["type"]]["dmg"]
	damage_hero(int(round(randi_range(dmg[0], dmg[1]) * float(m["dmg_mult"]))), Color(1.0, 0.3, 0.3))
	if abilities.ward_active() and talents.burning_ward() and m["alive"]:
		var fire := int(talents.Data.find("burning_ward")["fire"])
		feedback.flash(m["spr"], Color(1.6, 0.8, 0.3), monster_tint(m))
		hurt_monster(m, fire, false, Color(1.0, 0.5, 0.15))


# Marsh Rot (T50): damage over time; a rot kill is the hero's (hurt_monster -> kill_monster).
func tick_rot(m: Dictionary, delta: float) -> void:
	var dt := minf(delta, float(m["rot_t"]))
	m["rot_t"] -= delta
	m["rot_acc"] = float(m.get("rot_acc", 0.0)) + float(m["rot_dps"]) * dt
	var whole := int(m["rot_acc"])
	m["rot_acc"] -= whole
	if whole > 0:
		hurt_monster(m, whole, false, Color(0.5, 0.85, 0.35))
	if m["alive"]:
		m["spr"].modulate = monster_tint(m) * Color(0.7, 1.0, 0.6) if m["rot_t"] > 0.0 else monster_tint(m)


func update_monsters(delta: float) -> void:
	for m: Dictionary in monsters:
		var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
		if not m["alive"]:
			m["corpse_t"] -= delta
			m["respawn_t"] -= delta
			if m["summoned"] or m.get("dev", false):   # dev-menu spawns (T38) never revive
				if m["corpse_t"] <= 0.0:
					m["remove"] = true
			elif map_def.get("respawns", true) and mt["respawn"] >= 0.0 and m["respawn_t"] <= 0.0 and tile_free(m["home"]):
				revive_monster(m)
			m["tell_t"] = 0.0
			update_monster_anim(m, delta)
			continue
		if m["dummy"]:
			update_monster_anim(m, delta)   # gym dummies only stand
			continue
		if float(m.get("rot_t", 0.0)) > 0.0:
			tick_rot(m, delta)
			if not m["alive"]:
				continue
		if not m["engaged"] and cheb(m["pos"] - player) > AI_SLEEP:
			continue   # far away: don't think until the hero comes near
		m["draw"] = (m["draw"] as Vector2).move_toward(Vector2(m["pos"]), delta * float(m["speed"]))
		if m["appearing"]:
			update_monster_anim(m, delta)
			continue
		m["move_t"] -= delta
		m["atk_t"] -= delta
		var pos: Vector2i = m["pos"]
		var d: Vector2i = player - pos
		var dist := cheb(d)
		if m["tell_t"] > 0.0:
			m["tell_t"] -= delta
			if m["tell_t"] <= 0.0:
				resolve_tell(m)
			update_monster_anim(m, delta)
			continue
		if float(m.get("stun_t", 0.0)) > 0.0:
			m["stun_t"] -= delta   # stunned (a wind-up already begun finishes)
			update_monster_anim(m, delta)
			continue
		if m["engaged"] and (hero_dead or cheb(pos - m["home"]) > LEASH or dist > int(mt["aggro"]) + 6):
			disengage(m)
		if m["boss"] and update_boss(m, delta):
			update_monster_anim(m, delta)
			continue
		if not hero_dead and dist <= 1:
			if not m["engaged"]:
				sound.play("cry_" + str(m["type"]), pos)
			m["engaged"] = true
			if m["atk_t"] <= 0.0 and not m["biting"]:
				start_tell(m, d)
		elif not m["biting"]:
			if not m["engaged"] and not hero_dead and dist <= int(mt["aggro"]):
				var p := path_to(pos, player)
				if p.size() >= 2 and p.size() - 1 <= int(mt["aggro"]) + 4:
					m["engaged"] = true
					sound.play("cry_" + str(m["type"]), pos)
			var goal: Vector2i = player if m["engaged"] else m["home"]
			if m["move_t"] <= 0.0 and pos != goal:
				m["move_t"] = float(mt["move"])
				var path := path_to(pos, goal)
				if path.size() >= 2 and tile_free(path[1]):
					var s: Vector2i = path[1] - pos
					m["face"] = dir_name(s)
					m["pos"] = path[1]
					# Diagonal steps are ~1.41 tiles; scale speed so every step takes the same time
					m["speed"] = Vector2(s).length() / float(mt["move"])
		update_monster_anim(m, delta)
	for i in range(monsters.size() - 1, -1, -1):
		if monsters[i]["remove"]:
			(monsters[i]["spr"] as Node).queue_free()
			if is_same(attack_target, monsters[i]):
				attack_target = null
			monsters.remove_at(i)


# Boss phases and telegraphed attacks. Returns true while the boss is busy casting.
func update_boss(m: Dictionary, delta: float) -> bool:
	if hero_dead or not m["engaged"]:
		return false
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	var frac := float(m["hp"]) / float(mt["hp"])
	if not m["called_cubs"] and frac <= 0.5:
		m["called_cubs"] = true
		summon_cubs(m)
		show_banner("Old Ember calls her cubs!")
	if not m["enraged"] and frac <= 0.25:
		m["enraged"] = true
		(m["spr"] as Sprite2D).modulate = Color(1.4, 0.55, 0.25)
		show_banner("Old Ember is enraged!")
	if m["cast"] != null:
		var c: Dictionary = m["cast"]
		c["t"] -= delta
		if c["t"] <= 0.0:
			resolve_cast(m, c)
		return true
	m["cast_cd"] -= delta
	if m["cast_cd"] <= 0.0 and not m["biting"]:
		start_cast(m)
		return true
	return false


func start_cast(m: Dictionary) -> void:
	sound.play("boss_cast", m["pos"])
	var kind: String = m["next_cast"]
	var centre: Vector2i = m["pos"] if kind == "slam" else player
	var radius := 2 if kind == "slam" else 1
	var tiles: Array[Vector2i] = []
	for dy in range(-radius, radius + 1):
		for dx in range(-radius, radius + 1):
			var t := centre + Vector2i(dx, dy)
			if not is_solid(t) and not (kind == "slam" and t == m["pos"]):
				tiles.append(t)
	m["cast"] = {"kind": kind, "tiles": tiles, "t": BOSS_CAST_TIME}
	m["next_cast"] = "firefall" if kind == "slam" else "slam"
	m["cast_cd"] = BOSS_CAST_GAP_ENRAGED if m["enraged"] else BOSS_CAST_GAP
	var d: Vector2i = player - m["pos"]
	if d != Vector2i.ZERO:
		m["face"] = dir_name(Vector2i(signi(d.x), signi(d.y)))
	show_banner("Old Ember rears up — get clear!" if kind == "slam" else "Embers rain down — move!")


func resolve_cast(m: Dictionary, c: Dictionary) -> void:
	m["cast"] = null
	m["biting"] = true
	m["bite_done"] = true  # play the attack animation without an extra bite
	m["anim_t"] = 0.0
	var tiles: Array[Vector2i] = c["tiles"]
	flashes.append({"tiles": tiles, "age": 0.0})
	if player in tiles:
		damage_hero(BOSS_SLAM_DMG if c["kind"] == "slam" else BOSS_FIREFALL_DMG, Color(1.0, 0.55, 0.1))


func summon_cubs(boss: Dictionary) -> void:
	var placed := 0
	for r in range(2, 4):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if placed >= 3 or maxi(absi(dx), absi(dy)) != r:
					continue
				var t: Vector2i = boss["pos"] + Vector2i(dx, dy)
				if (dx + dy) % 2 == 0 and tile_free(t):
					var cub := spawn_monster("cub", t, true, true)
					cub["engaged"] = true
					placed += 1


func update_monster_anim(m: Dictionary, delta: float) -> void:
	var spr: Sprite2D = m["spr"]
	var a := "Idle"
	var loop := true
	var fps := IDLE_FPS
	if not m["alive"]:
		a = "Death"
		loop = false
		fps = DEATH_FPS
	elif m["appearing"]:
		a = "Appear"
		loop = false
		fps = APPEAR_FPS
	elif m["biting"]:
		a = "Attack"
		loop = false
		fps = ATTACK_FPS
	elif (m["draw"] as Vector2).distance_to(Vector2(m["pos"])) > 0.05:
		a = "Run"
		fps = RUN_FPS
	if a != m["anim"]:
		m["anim"] = a
		m["anim_t"] = 0.0
	m["anim_t"] += delta
	var set_id: String = MonsterTypes.TYPES[m["type"]].get("set", "fox")
	if a == "Appear" and get_tex(set_id, "Appear", m["face"]) == null:
		m["appearing"] = false   # sets without a rise-from-the-ground animation just pop in
		a = "Idle"
		m["anim"] = a
	var prog := show_frame(spr, set_id, a, m["face"], m["anim_t"], fps, loop)
	if a == "Appear" and prog >= 1.0:
		m["appearing"] = false
	if a == "Attack":
		if not m["bite_done"] and prog >= 0.5:
			m["bite_done"] = true
			monster_bite(m)
		if prog >= 1.0:
			m["biting"] = false
	spr.position = grid_to_screen(m["draw"]) + Vector2(0, GROUND_DROP)
	if not m["alive"] and m["corpse_t"] <= 0.0:
		spr.visible = false


# ---------------------------------------------------------------- frame

func update_floaters(delta: float) -> void:
	for i in range(floaters.size() - 1, -1, -1):
		floaters[i]["age"] += delta
		if floaters[i]["age"] > 1.0:
			floaters.remove_at(i)
	for gi: Dictionary in ground_items:
		gi["age"] += delta
	for i in range(fire_rings.size() - 1, -1, -1):
		fire_rings[i]["age"] += delta
		if fire_rings[i]["age"] > 0.5:
			fire_rings.remove_at(i)
	for i in range(bolts.size() - 1, -1, -1):
		bolts[i]["age"] += delta
		if bolts[i]["age"] > 0.25:
			bolts.remove_at(i)
	for i in range(flashes.size() - 1, -1, -1):
		flashes[i]["age"] += delta
		if flashes[i]["age"] > 0.4:
			flashes.remove_at(i)


func update_ui(delta: float) -> void:
	if shop_ui.visible:
		var near := false
		for n: Dictionary in npcs:
			if NPC_TYPES[n["kind"]].get("shop", false) and cheb(n["pos"] - player) <= TRADE_LEAVE:
				near = true
		if not near or hero_dead:
			shop_ui.visible = false
	if quest_ui.visible:
		var qnear := false
		for n: Dictionary in npcs:
			if NPC_TYPES[n["kind"]].get("quest", "") != "" and cheb(n["pos"] - player) <= TRADE_LEAVE:
				qnear = true
		if not qnear or hero_dead:
			quest_ui.close()
	hud.refresh()
	banner_t = maxf(0.0, banner_t - delta)
	banner.modulate.a = clampf(banner_t, 0.0, 1.0)


func _process(delta: float) -> void:
	if map_def.get("day_night", false):
		daynight.advance(delta)
		shadow_root.modulate = Color(1, 1, 1, daynight.shadow_strength())
	update_monsters(delta)
	update_npcs(delta)
	update_floaters(delta)
	if hero_dead:
		dead_time += delta
		if dead_time > HERO_RESPAWN:
			respawn_hero()
	elif not attacking and not moving:
		decide_hero_action()
	camera.position = grid_to_screen(draw_grid)
	update_hero(delta)
	sync_actor_shadows()
	update_ui(delta)
	update_lights()
	sound.follow(map_id, map_def, player, map_def.get("day_night", false) and daynight.lamps_on())
	update_prop_fade()
	fx_layer.queue_redraw()
	overlay.queue_redraw()
	if minimap.visible:
		minimap.queue_redraw()


func update_lights() -> void:
	var amb: Color = daynight.ambient() if map_def.get("day_night", false) else map_def.get("ambient", Color.WHITE)
	var grade: Dictionary = map_def.get("grade", {})
	light_mat.set_shader_parameter("saturation", grade.get("saturation", 1.0))
	light_mat.set_shader_parameter("contrast", grade.get("contrast", 1.0))
	light_mat.set_shader_parameter("brightness", grade.get("brightness", 1.0))
	var gt: Color = grade.get("tint", Color.WHITE)
	light_mat.set_shader_parameter("tint", Vector3(gt.r, gt.g, gt.b))
	light_mat.set_shader_parameter("vignette", grade.get("vignette", 0.0))
	daynight.fade_glows(lamp_glows if map_def.get("day_night", false) else [])
	var daylight := amb.r >= 0.99 and amb.g >= 0.99 and amb.b >= 0.99
	var xf := get_viewport().get_canvas_transform()
	var vs := get_viewport().get_visible_rect().size
	var now := Time.get_ticks_msec() / 1000.0
	var ls := PackedVector4Array()
	var cs := PackedVector4Array()
	var add := func(world: Vector2, radius: float, strength: float, col: Color) -> void:
		var p: Vector2 = xf * world
		if daylight or ls.size() >= MAX_LIGHTS or p.x < -radius or p.y < -radius or p.x > vs.x + radius or p.y > vs.y + radius:
			return
		ls.append(Vector4(p.x, p.y, radius, strength))
		cs.append(Vector4(col.r, col.g, col.b, 0.0))
	# The hero's light first so it is never dropped.
	add.call(grid_to_screen(draw_grid) + Vector2(0, -20), 360.0, 1.0, Color(1.0, 0.88, 0.7))
	for m: Dictionary in monsters:
		if m["cast"] != null:
			var c: Dictionary = m["cast"]
			var k: float = 1.0 - c["t"] / BOSS_CAST_TIME
			var mid := Vector2.ZERO
			for t: Vector2i in c["tiles"]:
				mid += Vector2(t)
			mid /= maxf(1.0, c["tiles"].size())
			add.call(grid_to_screen(mid), 260.0, 0.4 + 0.6 * k, Color(1.0, 0.4, 0.1))
	for f: Dictionary in flashes:
		var mid := Vector2.ZERO
		for t: Vector2i in f["tiles"]:
			mid += Vector2(t)
		mid /= maxf(1.0, f["tiles"].size())
		add.call(grid_to_screen(mid), 300.0, 1.5 * (1.0 - f["age"] / 0.4), Color(1.0, 0.7, 0.3))
	for p: Dictionary in portals:
		if not p.get("needs_clear", false) or cleared:
			add.call(grid_to_screen(Vector2(p["tile"])), 200.0, 0.9, p["color"])
	for tc: Dictionary in torches:
		var tf := 0.85 + 0.1 * sin(now * 13.0 + tc["phase"]) + 0.05 * sin(now * 7.3 + tc["phase"] * 2.0)
		add.call(tc["pos"], 280.0, 0.95 * tf, Color(1.0, 0.7, 0.4))
	for ml: Dictionary in map_lights:
		var mf := 0.9 + 0.07 * sin(now * 9.0 + ml["phase"]) + 0.03 * sin(now * 5.1 + ml["phase"] * 2.0)
		add.call(ml["pos"], ml["radius"], ml["strength"] * mf, Color(1.0, 0.68, 0.38))
	if map_def.get("day_night", false) and daynight.lamps_on():
		for lp: Vector2 in lamps:
			add.call(lp, 300.0, 0.9, Color(1.0, 0.75, 0.42))
		for dl: Vector2 in door_lamps:
			add.call(dl + Vector2(0, 40), 200.0, 0.7, DayNight.LAMP_COLOUR)
	for gi: Dictionary in ground_items:
		var r: String = Inventory.info(gi["id"]).get("rarity", "common")
		if r != "common":
			add.call(grid_to_screen(Vector2(gi["tile"])), 120.0 if r == "rare" else 80.0, 0.7, Inventory.rarity_color(gi["id"]))
	for g: Dictionary in glows:
		var fl := 0.8 + 0.2 * sin(now * 7.0 + g["phase"]) * sin(now * 2.3 + g["phase"])
		var big: bool = g["vent"]
		add.call(grid_to_screen(Vector2(g["tile"])), 220.0 if big else 120.0, (0.9 if big else 0.55) * fl, Color(1.0, 0.45, 0.12))
	var count := ls.size()
	while ls.size() < MAX_LIGHTS:
		ls.append(Vector4.ZERO)
		cs.append(Vector4.ZERO)
	light_mat.set_shader_parameter("ambient", Vector3(amb.r, amb.g, amb.b))
	light_mat.set_shader_parameter("view_size", vs)
	light_mat.set_shader_parameter("count", count)
	light_mat.set_shader_parameter("lights", ls)
	light_mat.set_shader_parameter("colors", cs)


func diamond(c: Vector2, k := 1.0) -> PackedVector2Array:
	var hw := TILE_W * 0.5 * k
	var hh := TILE_H * 0.5 * k
	return PackedVector2Array([c + Vector2(0, -hh), c + Vector2(hw, 0), c + Vector2(0, hh), c + Vector2(-hw, 0)])


# Each ground texture covers "ground_span" tiles (data/maps.gd), so real-world
# photos keep a believable scale; FLOOR_SPAN is the default.
func uv_of(p: Vector2, g := -1) -> Vector2:
	return p / (ground_spans[g] if g >= 0 else FLOOR_SPAN)


func ground_corners(t: Vector2i) -> PackedVector2Array:
	var x := float(t.x)
	var y := float(t.y)
	return PackedVector2Array([Vector2(x - 0.5, y - 0.5), Vector2(x + 0.5, y - 0.5), Vector2(x + 0.5, y + 0.5), Vector2(x - 0.5, y + 0.5)])


# All water as one static mesh; water.gdshader animates it on the GPU.
func build_water() -> void:
	for c in water_root.get_children():
		c.queue_free()
	var g := ground_names.find("water")
	if g < 0 or water_tiles.is_empty():
		return
	var verts := PackedVector2Array()
	var uvs := PackedVector2Array()
	var under: Array[Vector2i] = water_tiles.duplicate()
	if splat_mat != null:
		# the ground's soft shore edge lets water show through: lay water under it too
		var seen := {}
		for t in water_tiles:
			seen[t] = true
		for t in water_tiles:
			for dy in range(-1, 2):
				for dx in range(-1, 2):
					var n := t + Vector2i(dx, dy)
					if not seen.has(n) and ground_at(n) >= 0:
						seen[n] = true
						under.append(n)
	for t in under:
		var pts := diamond(grid_to_screen(Vector2(t)))
		var gc := ground_corners(t)
		for k in [0, 1, 2, 0, 2, 3]:
			verts.append(pts[k])
			uvs.append(uv_of(gc[k], g))
	var mi := MeshInstance2D.new()
	var white := PackedColorArray()
	white.resize(verts.size())
	white.fill(Color.WHITE)   # meshes without vertex colours come through as transparent black
	mi.mesh = make_mesh(verts, white, uvs)
	mi.texture = ttex("water")
	var mat := ShaderMaterial.new()
	mat.shader = WaterShader
	mi.material = mat
	water_root.add_child(mi)


# A 2D triangle-list mesh; colors may be empty.
func make_mesh(verts: PackedVector2Array, cols: PackedColorArray, uvs: PackedVector2Array) -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	if not cols.is_empty():
		arrays[Mesh.ARRAY_COLOR] = cols
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return m


func build_chunks() -> void:
	for c: Node in chunk_nodes:
		c.queue_free()
	chunk_nodes.clear()
	build_splat()
	build_water()
	for cy in range(0, map_h, CHUNK):
		for cx in range(0, map_w, CHUNK):
			var r := Rect2i(cx, cy, mini(CHUNK, map_w - cx), mini(CHUNK, map_h - cy))
			for pair in [[ground_root, draw_ground], [decal_root, draw_decals]]:
				var ch := Chunk.new()
				ch.rect = r
				ch.fn = pair[1]
				if pair[0] == ground_root and splat_mat != null:
					ch.material = splat_mat
				(pair[0] as Node).add_child(ch)
				chunk_nodes.append(ch)


# Ground for one chunk: see draw_ground_splat (ground.gdshader does the blending).
func draw_ground(ci: CanvasItem, rect: Rect2i) -> void:
	if not ground.is_empty() and splat_mat != null:
		draw_ground_splat(ci, rect)


# ground.gdshader blends all of a map's ground types in one pass; the map's
# "splat" entry tunes it. Builds the per-tile weight textures and the shared material.
func build_splat() -> void:
	splat_mat = null
	var cfg: Dictionary = map_def.get("splat", {})
	if ground_names.is_empty():
		return
	if ground_names.size() > SPLAT_MAX:
		push_error("%s has %d ground types; ground.gdshader blends at most %d" % [map_id, ground_names.size(), SPLAT_MAX])
		return
	var imgs := [Image.create(map_w, map_h, false, Image.FORMAT_RGBA8), Image.create(map_w, map_h, false, Image.FORMAT_RGBA8)]
	for y in map_h:
		for x in map_w:
			var g := ground[y * map_w + x]
			if g >= 0:
				var c := Color(0, 0, 0, 0)
				c[g % 4] = 1.0
				(imgs[g / 4] as Image).set_pixel(x, y, c)
	splat_mat = ShaderMaterial.new()
	splat_mat.shader = GroundShader
	splat_mat.set_shader_parameter("weights0", ImageTexture.create_from_image(imgs[0]))
	splat_mat.set_shader_parameter("weights1", ImageTexture.create_from_image(imgs[1]))
	splat_mat.set_shader_parameter("noise", load("res://tiles/noise.png"))
	splat_mat.set_shader_parameter("map_size", Vector2(map_w, map_h))
	var relief: Dictionary = cfg.get("relief", {})
	var rigid: Array = cfg.get("rigid", [])
	# One Texture2DArray holds every ground (phone browsers' WebGL ran out of
	# samplers with one sampler2D per ground): RGBA8, 384 px, mipmapped. Water
	# and unused slots repeat layer 0 and are never sampled.
	var layers: Array[Image] = []
	var info := PackedVector4Array()
	for i in SPLAT_MAX:
		var gname: String = ground_names[i] if i < ground_names.size() else ""
		info.append(Vector4(ground_spans[i] if gname != "" else 1.0, float(relief.get(gname, 0.3)),
			1.0 if gname in rigid else 0.0, 1.0 if gname == "water" else 0.0))
		var img: Image = null
		if gname != "" and gname != "water":
			var t := ttex(gname)
			if t != null:
				img = t.get_image()
				if img != null and img.is_compressed():
					img.decompress()
		if img != null and not img.is_compressed():
			img = img.duplicate()
			img.clear_mipmaps()
			img.convert(Image.FORMAT_RGBA8)
			img.resize(GROUND_LAYER_PX, GROUND_LAYER_PX, Image.INTERPOLATE_LANCZOS)
			img.generate_mipmaps()
		else:
			img = null
		layers.append(img)
	var fallback: Image = null
	for img in layers:
		if img != null:
			fallback = img
			break
	if fallback == null:
		fallback = Image.create(GROUND_LAYER_PX, GROUND_LAYER_PX, true, Image.FORMAT_RGBA8)
	for i in layers.size():
		if layers[i] == null:
			layers[i] = fallback
	var grounds := Texture2DArray.new()
	grounds.create_from_images(layers)
	splat_mat.set_shader_parameter("grounds", grounds)
	splat_mat.set_shader_parameter("mat_info", info)
	for k in ["warp", "warp_large", "softness", "patch_strength", "antitile", "edge_grime", "wall_shadow"]:
		if cfg.has(k):
			splat_mat.set_shader_parameter(k, float(cfg[k]))


# True for water tiles out of reach of any shore (the ground pass can skip them).
func open_water(t: Vector2i) -> bool:
	var water := ground_names.find("water")
	for dy in range(-1, 2):
		for dx in range(-1, 2):
			var n := ground_at(t + Vector2i(dx, dy))
			if n >= 0 and n != water:
				return false
	return true


# Splat ground for one chunk: a single mesh of tile diamonds whose UV is the grid
# position; ground.gdshader works out what to draw at each pixel.
func draw_ground_splat(ci: CanvasItem, rect: Rect2i) -> void:
	var water := ground_names.find("water")
	var verts := PackedVector2Array()
	var uvs := PackedVector2Array()
	for y in range(rect.position.y, rect.end.y):
		for x in range(rect.position.x, rect.end.x):
			var t := Vector2i(x, y)
			var g := ground[y * map_w + x]
			if g < 0 or (g == water and open_water(t)):
				continue
			var pts := diamond(grid_to_screen(Vector2(t)))
			var gc := ground_corners(t)
			for k in [0, 1, 2, 0, 2, 3]:
				verts.append(pts[k])
				uvs.append(gc[k])
	if verts.is_empty():
		return
	var white := PackedColorArray()
	white.resize(verts.size())
	white.fill(Color.WHITE)
	var m := make_mesh(verts, white, uvs)
	var chunk := ci as Chunk
	chunk.meshes = [m]
	ci.draw_mesh(m, null)   # no texture: COLOR is just the vertex colour, the shader does the rest


# Decals for one chunk, in their own layer so neighbouring chunks' ground never covers them.
func draw_decals(ci: CanvasItem, rect: Rect2i) -> void:
	for d: Dictionary in decals:
		if not rect.has_point(d["tile"]):
			continue
		var c: Vector2 = grid_to_screen(Vector2(d["tile"])) + d["off"]
		var src: Rect2 = theme["region"][d["tex"]]
		var dest := Rect2(c - src.size * 0.5, src.size)
		if d.has("anchor"):
			dest = Rect2(c - (d["anchor"] as Vector2), src.size)
		elif d["flip"]:   # a negative width mirrors it
			dest = Rect2(c.x + src.size.x * 0.5, c.y - src.size.y * 0.5, -src.size.x, src.size.y)
		ci.draw_texture_rect_region(theme["atlas"], dest, src)


# Per-frame effects on the ground: embers, loot, portals, telegraphs, shadows, target.
func draw_fx(ci: CanvasItem) -> void:
	if ground.is_empty():
		return
	var centre := grid_to_screen(draw_grid)
	var now_s := Time.get_ticks_msec() / 1000.0
	for g: Dictionary in glows:
		var c := grid_to_screen(Vector2(g["tile"]))
		if absf(c.x - centre.x) > 760 or absf(c.y - centre.y) > 460:
			continue
		var src: Rect2 = theme["region"][g["tex"]]
		var fl := 0.75 + 0.25 * sin(now_s * 7.0 + g["phase"])
		var size: Vector2 = src.size * (1.4 if g["vent"] else 1.0)
		ci.draw_texture_rect_region(theme["atlas"], Rect2(c - size * 0.5, size), src, Color(1.0, 1.0, 1.0, fl))

	for gi: Dictionary in ground_items:
		var c := grid_to_screen(Vector2(gi["tile"]))
		if absf(c.x - centre.x) > 760 or absf(c.y - centre.y) > 460:
			continue
		var age: float = gi["age"]
		var hop := -sin(clampf(age / 0.35, 0.0, 1.0) * PI) * 30.0
		var r: String = Inventory.info(gi["id"]).get("rarity", "common")
		if r != "common":
			var col := Inventory.rarity_color(gi["id"])
			col.a = 0.3 + 0.15 * sin(now_s * 4.0)
			ci.draw_colored_polygon(diamond(c, 0.6), col)
		var tex := item_icon(gi["id"])
		if tex != null:
			ci.draw_texture_rect(tex, Rect2(c + Vector2(-22, -34 + hop), Vector2(44, 44)), false)
		else:
			ci.draw_circle(c + Vector2(0, -12 + hop), 10, Inventory.rarity_color(gi["id"]))

	var now := Time.get_ticks_msec() / 1000.0
	for p: Dictionary in portals:
		if p.get("needs_clear", false) and not cleared:
			continue
		var pc := grid_to_screen(Vector2(p["tile"]))
		var col: Color = p["color"]
		for i in 3:
			var k := fmod(now * 0.8 + i / 3.0, 1.0)
			var ring := col
			ring.a = 1.0 - k
			var pts := diamond(pc, 0.25 + 0.75 * k)
			pts.append(pts[0])
			ci.draw_polyline(pts, ring, 3.0)
		ci.draw_colored_polygon(diamond(pc, 0.35), Color(col, 0.6))

	for m: Dictionary in monsters:
		if m["cast"] == null:
			continue
		var c: Dictionary = m["cast"]
		var pulse: float = 0.25 + 0.2 * sin(now * 14.0) + 0.35 * (1.0 - c["t"] / BOSS_CAST_TIME)
		for t: Vector2i in c["tiles"]:
			var pts := diamond(grid_to_screen(Vector2(t)), 0.92)
			ci.draw_colored_polygon(pts, Color(0.95, 0.25, 0.05, pulse))
			pts.append(pts[0])
			ci.draw_polyline(pts, Color(1.0, 0.6, 0.2, 0.9), 2.0)
	for f: Dictionary in flashes:
		var a: float = 0.8 * (1.0 - f["age"] / 0.4)
		for t: Vector2i in f["tiles"]:
			ci.draw_colored_polygon(diamond(grid_to_screen(Vector2(t))), Color(1.0, 0.75, 0.3, a))

	var tp := diamond(grid_to_screen(Vector2(target)))
	tp.append(tp[0])
	ci.draw_polyline(tp, Color(0.9, 0.8, 0.2), 2.0)

	for fr: Dictionary in fire_rings:
		var k: float = fr["age"] / 0.5
		var pts := diamond(grid_to_screen(draw_grid), (float(fr["range"]) * 2.0 + 1.0) * k)
		pts.append(pts[0])
		ci.draw_polyline(pts, Color(1.0, 0.55, 0.15, 1.0 - k), 6.0)
		ci.draw_polyline(pts, Color(1.0, 0.9, 0.5, 1.0 - k), 2.0)
	for b: Dictionary in bolts:
		var a: float = 1.0 - b["age"] / 0.25
		var bc: Color = b.get("col", Color(0.8, 0.9, 1.0))
		ci.draw_line(b["from"], b["to"], Color(bc.r, bc.g, bc.b, a), 4.0)
		ci.draw_line(b["from"], b["to"], Color(1, 1, 1, a), 1.5)
	for n: Dictionary in npcs:
		if cheb(n["pos"] - player) > 16:
			continue
		var nudge: Vector2 = NPC_TYPES[n["kind"]].get("nudge", Vector2.ZERO)    # under the pianist's bench
		ci.draw_set_transform(grid_to_screen(n["draw"] + nudge), 0.0, Vector2(1.0, 0.5))
		ci.draw_circle(Vector2.ZERO, float(NPC_TYPES[n["kind"]].get("blob", 22.0)), Color(0, 0, 0, 0.3))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	for m: Dictionary in monsters:
		var mspr: Sprite2D = m["spr"]
		if not m["alive"] and not mspr.visible:
			continue
		if cheb(m["pos"] - player) > 16:
			continue
		var sc: float = m["scale"]
		var mc := grid_to_screen(m["draw"])
		ci.draw_set_transform(mc, 0.0, Vector2(1.0, 0.5))
		ci.draw_circle(Vector2.ZERO, 26.0 * sc, Color(0, 0, 0, 0.35))
		ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		if m["alive"] and not mspr.visible:
			ci.draw_circle(mc + Vector2(0, -28 * sc), 24.0 * sc, (MonsterTypes.TYPES[m["type"]]["tint"] as Color) * Color(0.9, 0.5, 0.1))
	ci.draw_set_transform(centre, 0.0, Vector2(1.0, 0.5))
	ci.draw_circle(Vector2.ZERO, 24.0, Color(0, 0, 0, 0.35))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if not hero.visible:
		ci.draw_circle(centre + Vector2(0, -16), 18, Color(0.8, 0.2, 0.2))




func _draw_overlay() -> void:
	var font := ThemeDB.fallback_font
	for p: Dictionary in portals:
		if p.get("needs_clear", false) and not cleared:
			continue
		var pc := grid_to_screen(Vector2(p["tile"])) + Vector2(-120, -70)
		overlay.draw_string_outline(font, pc, p["label"], HORIZONTAL_ALIGNMENT_CENTER, 240, 22, 6, Color.BLACK)
		overlay.draw_string(font, pc, p["label"], HORIZONTAL_ALIGNMENT_CENTER, 240, 22, p["color"])
	# Loot names; labels that would overlap are stacked upwards.
	var placed: Array[Rect2] = []
	for gi: Dictionary in ground_items:
		if cheb(gi["tile"] - player) > LABEL_RANGE:
			continue
		var gold: bool = gi["id"] == "gold"
		var text: String = "%d gold" % gi["gold"] if gold else Inventory.info(gi["id"])["name"]
		var col := Color(1.0, 0.82, 0.35) if gold else Inventory.rarity_color(gi["id"])
		var w := font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17).x + 8
		var r := Rect2(grid_to_screen(Vector2(gi["tile"])) + Vector2(-w * 0.5, -56), Vector2(w, 21))
		var moved := true
		while moved:
			moved = false
			for other in placed:
				if other.intersects(r):
					r.position.y = other.position.y - 22
					moved = true
		placed.append(r)
		overlay.draw_rect(r, Color(0, 0, 0, 0.45))
		var lp := r.position + Vector2(4, 16)
		overlay.draw_string_outline(font, lp, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, 4, Color.BLACK)
		overlay.draw_string(font, lp, text, HORIZONTAL_ALIGNMENT_LEFT, -1, 17, col)
	for n: Dictionary in npcs:
		if cheb(n["pos"] - player) > 9 or not NPC_TYPES[n["kind"]].get("label", true):
			continue
		var nc := grid_to_screen(n["draw"] + NPC_TYPES[n["kind"]].get("nudge", Vector2.ZERO)) + Vector2(-80, -150)
		var ncol: Color = NPC_TYPES[n["kind"]]["col"]
		overlay.draw_string_outline(font, nc, n["name"], HORIZONTAL_ALIGNMENT_CENTER, 160, 17, 5, Color.BLACK)
		overlay.draw_string(font, nc, n["name"], HORIZONTAL_ALIGNMENT_CENTER, 160, 17, ncol)
	for m: Dictionary in monsters:
		if not m["alive"] or m["boss"] or cheb(m["pos"] - player) > 18:
			continue
		var sc: float = m["scale"]
		var mc := grid_to_screen(m["draw"]) + Vector2(0, -110 * sc)
		var frac := float(m["hp"]) / float(m["maxhp"])
		if m["elite"]:
			var en: String = "%s %s" % [MonsterTypes.ELITE["prefix"], MonsterTypes.TYPES[m["type"]]["name"]]
			overlay.draw_string_outline(font, mc + Vector2(-80, -6), en, HORIZONTAL_ALIGNMENT_CENTER, 160, 15, 4, Color.BLACK)
			overlay.draw_string(font, mc + Vector2(-80, -6), en, HORIZONTAL_ALIGNMENT_CENTER, 160, 15, Color(1.0, 0.8, 0.4))
		overlay.draw_rect(Rect2(mc + Vector2(-28, 0), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		overlay.draw_rect(Rect2(mc + Vector2(-28, 0), Vector2(56 * frac, 7)), Color(0.8, 0.15, 0.15))
	if not hero_dead:
		var centre := grid_to_screen(draw_grid)
		var hf := float(hero_hp) / max_hp()
		overlay.draw_rect(Rect2(centre + Vector2(-28, -108), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		overlay.draw_rect(Rect2(centre + Vector2(-28, -108), Vector2(56 * hf, 7)), Color(0.2, 0.75, 0.2))
	for fl: Dictionary in floaters:
		var rise: float = fl["age"] * 40.0
		var col: Color = fl["col"]
		col.a = 1.0 - fl["age"]
		var fsize := 30
		if fl.get("pop", false):
			fsize = roundi(30.0 * lerpf(1.6, 1.0, clampf(fl["age"] / 0.15, 0.0, 1.0)))
		overlay.draw_string(font, fl["pos"] + Vector2(-20, -rise), fl["text"], HORIZONTAL_ALIGNMENT_LEFT, -1, fsize, col)
