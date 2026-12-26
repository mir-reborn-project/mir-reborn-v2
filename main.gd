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
const HERO_RUN_FPS := 22.0    # his clip has a runner's stride (its feet fit 30 at 7.4 m/s): slower would be slow motion, faster skates
const ATTACK_FPS := 30.0
# The blow (owner, 2026-12-25; feel.md): it counts on the swing's picture where the blade reaches the foe, not at the
# clip's middle; both hold still for BLOW_HOLD, and the clip then makes that up, so a swing takes as long as before.
const BLOW_FRAME := 5          # every hero weapon's, both bodies (tools/fight_check.py `reach`)
const BLOW_HOLD := 0.08
const CATCH_UP := 0.25         # the share faster the clip runs until the hold is made up
const RUN_CATCH := 0.6         # T199: the same for a man struck as he runs: his legs hurry through the bent stride he was held in
const GIVE_PX := 16.0          # a struck foe gives: pushed this far from the blow, leaning GIVE_LEAN with it, over GIVE_TIME
const GIVE_LEAN := 0.26
const GATHER := 0.7         # of a foe's wind-up, drawing back; the rest it holds, then strikes (bite_frame)
const GATHER_KEYED := 0.88  # the same where the clip has its own wind-up (BITES `keyed`): it loads on almost to the strike
const DRAW_BACK := 9.0      # px its body draws back with it; then it darts, DART_MOST at the most, to HERO_NEAR px of his middle (dart)
const DRAW_LEAN := 0.17     # and leans back this far (radians), more and more until it springs (bite_lean)
const DART_MOST := 44.0
const HERO_NEAR := 16.0
const DART_BACK := 260.0    # px a second: cut short it slides back
const FLINCH_FPS := 30.0        # a set with a Hit clip (tools/flinch.py) flinches instead of leaning, pushed
const FLINCH_PX := 14.0         # this far; less, and he seems to stay in the blow
const FLINCH_STOP := 0.13       # struck on his way he stops for this much of the clip, then hurries on to be in time
const GIVE_TIME := 0.36
const DEATH_FPS := 20.0
const APPEAR_FPS := 24.0

# Character sprites: packed by tools/pack_sprites.py into sprites/<set>/<Anim>_<dir>.png;
# Sprites.SPRITES holds each sheet's layout and where the feet are.
const Sprites := preload("res://data/sprites.gd")
const Props := preload("res://data/props.gd")

const Maps := preload("res://data/maps.gd")
const Dungeons := preload("res://data/dungeons.gd")   # T133: the first floors are generated too
const Interiors := preload("res://data/interiors.gd")
const Gyms := preload("res://data/gyms.gd")
const Elevation := preload("res://elevation.gd")
const MonsterTypes := preload("res://data/monster_types.gd")
const Items := preload("res://data/items.gd")
const Inventory := preload("res://inventory.gd")
const Quests := preload("res://quests.gd")
const QuestData := preload("res://data/quests.gd")
const InventoryUI := preload("res://inventory_ui.gd")
const Hud := preload("res://hud.gd")
const ShopUI := preload("res://shop_ui.gd")
const Skills := preload("res://skills.gd")      # T121: lessons, ranks, passives
const TrainUI := preload("res://train_ui.gd")  # T121: the trainer's panel
const Boat := preload("res://boat.gd")   # T100c
const OutsideView := preload("res://outside_view.gd")   # T128
const DevMenu := preload("res://dev_menu.gd")
const QuestUI := preload("res://quest_ui.gd")
const TalentUI := preload("res://talent_ui.gd")
const Talents := preload("res://talents.gd")
const Abilities := preload("res://abilities.gd")
const Fx := preload("res://fx.gd")   # strike and spell effects in motion (EFFECTS.md)
const Crew := preload("res://crew.gd")   # the Drowned Captain and his crew (owner, 2026-12-03)
const Stones := preload("res://stones.gd")   # T124: the stones' riders
const Feedback := preload("res://feedback.gd")
const Edges := preload("res://edges.gd")     # T196: the picture's shape
const World := preload("res://world.gd")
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
const SALT_CAST := 2.0   # T69: seconds to read a salt; a hit breaks it
const SALT_DRIFT_MIN := 30   # tiles the Drifting Salt carries you at least
const POTION_HEAL := 25
const POTION_COOLDOWN := 1.5
const TONIC_RESTORE := 30
const MP_REGEN_BASE := 0.5    # mana per second, plus MP_REGEN_PCT of max
const MP_REGEN_PCT := 0.02
const CORPSE_TIME := 2.5
const LEASH := 10             # tiles a monster will chase from home before giving up
const FLOOR_MEMORY := 600.0   # T70: seconds a dungeon floor keeps its monsters after you leave it
const STAIR_LABEL := 3        # T70: a stair's label shows only within this many tiles

const BOSS_CAST_TIME := 1.6
const BOSS_FIRST_CAST := 5.0
const BOSS_CAST_GAP := 9.0
const BOSS_CAST_GAP_ENRAGED := 6.0
const BOSS_SLAM_DMG := 20
const BOSS_FIREFALL_DMG := 16
const MAX_LIGHTS := 24      # must match lighting.gdshader
const LABEL_RANGE := 7      # tiles within which ground loot shows its name
const WaterShader := preload("res://water.gdshader")
const GroundShader := preload("res://ground.gdshader")
const HeroLook := preload("res://hero_look.gd")
const SeeThroughShader := preload("res://see_through.gdshader")
const RimShader := preload("res://rim.gdshader")
const SEE_THROUGH_R := 100.0  # px: radius of the window through things in front of the hero
# T196: through a boss: clear within "inner" px, solid from "outer", and the shape of a man, so that the hero is whole in it and
# the boss whole round it (a wider, fainter one made ghosts of both); "min_alpha" of the boss is left in the middle, "ease" s to open
const SEE_BOSS := {"inner": 22.0, "outer": 34.0, "tall": 0.48, "min_alpha": 0.08, "ease": 0.15}
const WILD_WALK := 1.4      # T58: wild animals, tiles per second walking; running is 2.5 times that
const WILD_FLY := 5.0
const AI_SLEEP := 20        # monsters/NPCs further than this (tiles) don't think
const SENTRY_RANGE := 5     # tiles within which sentries strike monsters
const SENTRY_COOLDOWN := 0.9
const THRALL_SPEED := 2.9   # tiles a second: the Captain and his crew trail the hero (T139b), 0.8 of his jog
const THRALL_RUN_FPS := 19.0
const TURNED_TINT := Color(0.55, 0.68, 0.52)   # T130: the turned dead, drained grey-green
const TURNED_BAR := Color(0.45, 0.8, 0.72)     # T130: their HP bar and name (turned_bar: the Dev menu's)
var turned_bar := TURNED_BAR
const PROP_BASE := 12.0     # px from a prop image's bottom edge to the tile centre (a prop sprite with no anchor in data/props.gd)
const MINIMAP_SCALE := 1.15
const WINDOW_FROM := 96      # T63: maps wider than this show a window round the hero
const WINDOW := 64
const EXPLORE_R := 6
const SLICE_W := 16         # building sprites are cut into columns this wide for depth sorting

const NPC_TYPES := {
	"sentry": {"names": ["Sentry"], "set": "sentry", "tint": Color(1, 1, 1), "scale": 1.05, "wander": 0, "col": Color(0.55, 0.75, 1.0),
		"label": false},   # T92: only people with names of their own wear name tags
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
	# The Drowned Captain and his sailors (crew.gd; owner, 2026-12-03): the Binding tree's familiar and his crew
	"captain": {"names": ["The Drowned Captain"], "set": "drowned", "tint": Color(0.72, 0.9, 0.95), "scale": 1.1, "wander": 0,
		"col": Color(0.6, 0.95, 0.85)},
	"sailor": {"names": ["Drowned Sailor"], "set": "skeleton", "tint": Color(0.5, 0.8, 0.76), "scale": 0.95, "wander": 0,   # sea-green: not the Warrens' own skeletons
		"col": Color(0.6, 0.95, 0.85), "label": false},
	# T130: a turned one (crew.gd) takes its monster's set, scale and arms
	"turned": {"names": ["Turned"], "set": "skeleton", "tint": TURNED_TINT, "scale": 1.0, "wander": 0, "col": TURNED_BAR, "label": false},
	"townsfolk": {"names": ["Dockhand", "Fishmonger", "Sailor", "Townsfolk", "Net Mender"], "set": "townsfolk", "label": false,
		"women": ["Fishmonger", "Net Mender"], "tint": Color(1, 1, 1), "scale": 0.97, "wander": 5, "col": Color(0.85, 0.85, 0.8)},
	"farmer": {"names": ["Farmer"], "set": "farmer", "tint": Color(1, 1, 1), "scale": 0.97, "wander": 4, "col": Color(0.9, 0.85, 0.6),
		"label": false},
	# "shop": click to trade (shop_ui.gd); "face": fixed facing instead of a random one
	"merchant": {"names": ["Odric the Pedlar"], "set": "merchant", "tint": Color(1, 1, 1), "scale": 1.0, "wander": 0,
		"col": Color(1.0, 0.78, 0.35), "shop": true, "face": "180"},
	# T100c: "ferry": click to be rowed across (boat.gd); each is placed by the map's "boatmen"
	"boatman": {"names": ["Boatman Corran"], "set": "townsfolk", "tint": Color(0.82, 0.88, 1.0), "scale": 0.97, "wander": 0,
		"col": Color(0.6, 0.8, 1.0), "ferry": true, "face": "135"},
	# T129a, T184: the traders on the road inland (trade_road.gd), packs on their backs; a tap gets a line (chatter.gd)
	"pedlar": {"names": ["Pedlar"], "set": "pedlar", "tint": Color(1, 1, 1), "idle_fps": IDLE_FPS * 2 / 3, "scale": 0.97, "wander": 0,
		"col": Color(1.0, 0.8, 0.5), "label": false},
	"carrier": {"names": ["Carrier"], "set": "carrier", "tint": Color(1, 1, 1), "idle_fps": IDLE_FPS * 2 / 3, "scale": 0.97, "wander": 0,
		"col": Color(0.75, 0.85, 1.0), "label": false, "nudge": Vector2(0.3, -0.3)},   # half a pace aside: climbing straight up the screen the two were one figure
	# "quest": click to talk to the quest-giver (data/quests.gd)
	"questgiver": {"names": ["Warden Hale"], "set": "warden", "tint": Color(1, 1, 1), "scale": 1.05, "wander": 0,
		"col": Color(0.9, 0.6, 1.0), "quest": "hale", "face": "180"},
	# T129c: the guard's captain in the barracks' yard, his bounties on the road's monsters (data/quests.gd)
	"guard_captain": {"names": ["Captain Hesketh"], "set": "sentry", "tint": Color(1.0, 0.88, 0.7), "scale": 1.1, "wander": 0,
		"col": Color(0.75, 0.85, 1.0), "quest": "hesketh", "face": "135", "beckons": false},     # (his "Attack" is a blow)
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
	# T121: the trainers (SKILLS.md section 4; "train": the class taught, train_ui.gd), existing sets recoloured
	"trainer_sellsword": {"names": ["Brennick, the Old Blade"], "set": "warden", "tint": Color(0.86, 0.8, 0.74), "scale": 1.05, "wander": 0,
		"col": Color(0.95, 0.7, 0.55), "train": "sellsword", "face": "180"},
	"trainer_ashcaller": {"names": ["Wenna the Chandler"], "set": "barkeep", "tint": Color(1.0, 0.86, 0.72), "scale": 1.0, "wander": 0,
		"col": Color(1.0, 0.6, 0.35), "train": "ashcaller", "face": "180"},
	"trainer_saltbinder": {"names": ["Elowen the Saltcooper"], "set": "gravedigger", "tint": Color(0.84, 0.92, 1.0), "scale": 1.0, "wander": 0,
		"col": Color(0.6, 0.9, 0.95), "train": "saltbinder", "face": "180"},
	# T41: a CC0 test character for Gate 9 to judge (only in the Lineup gym)
	# T52: the same test, Quaternius's Regular male in a villager's and a fighter's outfit
}
const TRADE_RANGE := 1       # tiles from the merchant at which the trade panel opens
const TRADE_LEAVE := 3       # walking further than this closes it
const LightingShader := preload("res://lighting.gdshader")
const PaletteLut := preload("res://tiles/palette_lut.png")

const BOSS_ENRAGE_SPEED := 0.7  # attack interval multiplier when enraged


# Calls a draw function on the main script with this node as the canvas.
class DrawLayer extends Node2D:
	var fn: Callable

	func _draw() -> void:
		fn.call(self)


# Overview in the corner, drawn in the same diamond orientation as the world. Maps wider than
# WINDOW_FROM tiles show a WINDOW-tile square round the hero (T63); `full` is the Map tab's
# whole map fitted to the screen. A map with "minimap": "explored" shows only tiles within
# EXPLORE_R of where the hero has walked this visit.
class Minimap extends Control:
	var game
	var tex: Texture2D
	var full := false
	var base: Image                 # the baked map; `tex` shows it (all of it, or what is explored)
	var shown: Image
	var seen := PackedByteArray()   # explored maps: 1 = walked near
	var last_tile := Vector2i(-9999, -9999)
	var k := MINIMAP_SCALE
	var off := Vector2.ZERO         # where the diamond sits inside the control
	var dsize := Vector2.ZERO       # the diamond's size

	func windowed() -> bool:
		return not full and maxi(game.map_w, game.map_h) > WINDOW_FROM

	func explored() -> bool:
		return game.map_def.get("minimap", "") == "explored"

	# The tiles on show: the whole map, or the window round the hero (kept inside the map).
	func view() -> Rect2:
		var w: int = game.map_w
		var h: int = game.map_h
		if not windowed():
			return Rect2(0, 0, w, h)
		var vw := mini(WINDOW, w)
		var vh := mini(WINDOW, h)
		var hero: Vector2 = game.draw_grid
		return Rect2(clampi(int(floor(hero.x)) - vw / 2, 0, w - vw), clampi(int(floor(hero.y)) - vh / 2, 0, h - vh), vw, vh)

	# Sizes and scale for the map just loaded (build_minimap calls it).
	func configure() -> void:
		var v := view()
		if full:
			var span: float = v.size.x + v.size.y
			k = minf(1180.0 / span, 590.0 / (span * 0.66))
			size = Edges.view(self).size
			position = Vector2.ZERO
			dsize = Vector2(span * k, span * k * 0.66)
			off = (size - dsize) * 0.5
			return
		k = MINIMAP_SCALE * 80.0 / WINDOW if windowed() else MINIMAP_SCALE
		var span: float = v.size.x + v.size.y
		dsize = Vector2(span * k, span * k * 0.66)
		size = Vector2(maxf(dsize.x, 170.0), dsize.y + 16.0)
		off = Vector2((size.x - dsize.x) * 0.5, 0)
		position = Vector2(1270 - size.x, 96)

	func grid_to_mini(g: Vector2) -> Vector2:
		var v := view()
		var r := g - v.position
		return Vector2((r.x - r.y) * k + v.size.y * k, (r.x + r.y) * k * 0.66) + off

	func show_tile(t: Vector2i) -> bool:
		if not explored():
			return true
		return t.x >= 0 and t.y >= 0 and t.x < game.map_w and t.y < game.map_h and seen[t.y * game.map_w + t.x] == 1

	# Explored maps: reveal what lies within EXPLORE_R of the hero's tile when it changes.
	func track(t: Vector2i) -> void:
		if t == last_tile or base == null:
			return
		last_tile = t
		if not explored():
			return
		var w: int = game.map_w
		var h: int = game.map_h
		for y in range(maxi(0, t.y - EXPLORE_R), mini(h, t.y + EXPLORE_R + 1)):
			for x in range(maxi(0, t.x - EXPLORE_R), mini(w, t.x + EXPLORE_R + 1)):
				if (x - t.x) * (x - t.x) + (y - t.y) * (y - t.y) <= EXPLORE_R * EXPLORE_R and seen[y * w + x] == 0:
					seen[y * w + x] = 1
					shown.set_pixel(x, y, base.get_pixel(x, y))
		(tex as ImageTexture).update(shown)

	# A new map: `img` is the baked tiles. Explored maps start with none showing.
	func set_map(img: Image) -> void:
		base = img
		last_tile = Vector2i(-9999, -9999)
		if explored():
			seen = PackedByteArray()
			seen.resize(game.map_w * game.map_h)
			shown = Image.create(game.map_w, game.map_h, false, Image.FORMAT_RGBA8)
			tex = ImageTexture.create_from_image(shown)
		else:
			tex = ImageTexture.create_from_image(img)
		configure()
		queue_redraw()

	func coords_text() -> String:
		return "%s %d:%d" % [game.map_def.get("name", ""), game.player.x, game.player.y]

	func _gui_input(event: InputEvent) -> void:
		if full and event is InputEventMouseButton and event.pressed:
			visible = false
			accept_event()

	func _draw() -> void:
		if tex == null:
			return
		var v := view()
		var o := Vector2(v.size.y * k, 0) + off
		var corners := PackedVector2Array([grid_to_mini(v.position), grid_to_mini(v.position + Vector2(v.size.x, 0)),
			grid_to_mini(v.end), grid_to_mini(v.position + Vector2(0, v.size.y))])
		var frame := PackedVector2Array()
		var mid := off + dsize * 0.5
		if full:
			draw_rect(Rect2(Vector2.ZERO, size), Color(0, 0, 0, 0.72))
		for c in corners:
			frame.append(c + (c - mid).normalized() * 4.0)
		draw_colored_polygon(frame, Color(0.05, 0.04, 0.03, 0.8 if not full else 0.95))
		draw_set_transform_matrix(Transform2D(Vector2(k, k * 0.66), Vector2(-k, k * 0.66), o))
		draw_texture_rect_region(tex, Rect2(Vector2.ZERO, v.size), v, Color(1, 1, 1, 0.92))
		draw_set_transform_matrix(Transform2D.IDENTITY)
		var font := ThemeDB.fallback_font
		for p: Dictionary in game.portals:
			if not p.get("needs_clear", false) or game.cleared:
				var pt: Vector2i = p["tile"]
				if not v.has_point(Vector2(pt) + Vector2(0.5, 0.5)) or not show_tile(pt):
					continue
				var pp := grid_to_mini(Vector2(pt) + Vector2(0.5, 0.5))
				draw_circle(pp, 3.5, p["color"])
				if full and (Maps.MAPS.has(p["to"]) or Dungeons.FLOORS.has(p["to"])) and (Maps.MAPS[p["to"]] if Maps.MAPS.has(p["to"]) else Dungeons.FLOORS[p["to"]]).get("theme") != "saltmere":    # dungeon mouths and stairs, not house doors (T92: nor the inn)
					var lbl: String = p["label"]
					var lw := font.get_string_size(lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 16).x
					var lp := pp + Vector2(-lw * 0.5, -9)
					draw_string_outline(font, lp, lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, 4, Color.BLACK)
					draw_string(font, lp, lbl, HORIZONTAL_ALIGNMENT_LEFT, -1, 16, p["color"].lightened(0.3))
		for n: Dictionary in game.npcs:
			var nt: Vector2 = n["draw"]
			if not v.has_point(nt + Vector2(0.5, 0.5)) or not show_tile(Vector2i(nt)):
				continue
			if n["kind"] == "sentry" or n["kind"] in Crew.KINDS:
				draw_circle(grid_to_mini(nt + Vector2(0.5, 0.5)), 1.8, Color(0.5, 0.75, 1.0))
			elif NPC_TYPES[n["kind"]].get("shop", false):
				draw_circle(grid_to_mini(nt + Vector2(0.5, 0.5)), 3.0, Color(1.0, 0.78, 0.35))
		for m: Dictionary in game.monsters:
			var mt: Vector2 = m["draw"]
			if m["alive"] and v.has_point(mt + Vector2(0.5, 0.5)) and show_tile(Vector2i(mt)):
				draw_circle(grid_to_mini(mt + Vector2(0.5, 0.5)), 1.6, Color(1.0, 0.3, 0.2))
		var hp := grid_to_mini(game.draw_grid + Vector2(0.5, 0.5))
		draw_circle(hp, 3.5, Color.BLACK)
		draw_circle(hp, 2.5, Color.WHITE)
		var txt := coords_text()
		var tw := font.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 14).x
		var tp := Vector2((size.x - tw) * 0.5, off.y + dsize.y + 13) if not full else Vector2((size.x - tw) * 0.5, 50)
		draw_string_outline(font, tp, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 14 if not full else 14, 4, Color.BLACK)
		draw_string(font, tp, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.95, 0.78, 0.45))


# A flickering torch on a wall face. Lights come from update_lights().
class Torch extends Node2D:
	var outward := Vector2.ZERO
	var phase := 0.0
	var height := WALL_H * 0.55    # px above the face's foot (T136: a map's "torch_height")
	const FLAME := preload("res://fx/fx_torch.png")
	var sconce: Texture2D = null   # T146: the rendered iron sconce (a theme's prop_sconce_0/_1), its anchor on the face
	var anchor := Vector2.ZERO

	# the flame's foot, from the face's foot: on the sconce's pitch head, ~0.38 m out and ~0.44 m up its cage
	func flame_pos() -> Vector2:
		if sconce != null:
			return Vector2(0, -height) + outward * 19 + Vector2(0, -22)
		return Vector2(0, -height) + outward * 7 + Vector2(0, -12)

	func _process(_delta: float) -> void:
		queue_redraw()

	func flame(at: Vector2, w: float, h: float, sway: float, c: Color) -> void:
		draw_colored_polygon(PackedVector2Array([
			at + Vector2(-w * 0.5, 0), at + Vector2(-w * 0.4 + sway * 0.5, -h * 0.45),
			at + Vector2(sway, -h), at + Vector2(w * 0.4 + sway * 0.5, -h * 0.45),
			at + Vector2(w * 0.5, 0), at + Vector2(0, w * 0.3)]), c)

	func _draw() -> void:
		var t := Time.get_ticks_msec() / 1000.0
		var base := Vector2(0, -height)
		var tip := flame_pos()
		if sconce != null:
			draw_texture(sconce, base - anchor)
		else:
			draw_rect(Rect2(base + Vector2(-4, -2), Vector2(8, 10)), Color(0.1, 0.09, 0.08))
			draw_line(base + Vector2(0, 4), tip, Color(0.3, 0.2, 0.12), 4.0)
		if sconce != null:   # T146: the rendered flame (fx_torch's steady frames, either row), the glow left to the light
			var fr: int = [2, 3, 4, 3][int(t * 9.0 + phase * 3.0) % 4]
			var row := int(phase * 10.0) % 2
			var s := 0.44 * (1.0 + 0.07 * sin(t * 13.0 + phase) + 0.04 * sin(t * 7.3 + phase * 2.0))
			draw_texture_rect_region(FLAME, Rect2(tip + Vector2(-48, -92) * s, Vector2(96, 96) * s), Rect2(fr * 96, row * 96, 96, 96))
			return
		var f := 1.0 + 0.15 * sin(t * 13.0 + phase) + 0.1 * sin(t * 7.3 + phase * 2.0)
		var sway := 2.5 * sin(t * 5.0 + phase)
		draw_circle(tip + Vector2(0, -6), 18 * f, Color(1.0, 0.5, 0.1, 0.16))
		flame(tip, 12 * f, 24 * f, sway, Color(1.0, 0.42, 0.08))
		flame(tip, 8 * f, 16 * f, sway * 0.7, Color(1.0, 0.72, 0.22))
		flame(tip, 4 * f, 9 * f, sway * 0.4, Color(1.0, 0.95, 0.7))


var map_id := ""
var map_def: Dictionary = {}
var map_w := 0
var map_h := 0
var astar: AStarGrid2D
var floor_tiles: Array[Vector2i] = []
var markers := {}
var portals: Array = []
var cleared := false
var floor_memory := {}       # T70: map id -> {"t": when left, "mons": {spawn tile: the monster's state}}
var floor_skew := 0.0        # T70: seconds added to the floors' clock (tests)
var wall_nodes: Array = []   # walls and props, freed on map change
var torches: Array = []
var map_lights: Array = []   # fixed warm lights a map lists under "lights" (hearth, candles)
var lamp_glows: Array = []   # glow holders on lantern glass, one per lamppost
var door_lamps: Array = []   # T90: world positions of the lit door lanterns' glass (day_night maps)
var lamps: Array = []   # world positions of lampposts and the lighthouse light (day_night maps)
var daynight = DayNight.new()
var world := World.new()   # T59: the map code (world.gd); map state stays here
var ground_items: Array = []
var item_icons := {}
var last_pickup_tile := Vector2i(-1, -1)
var inv = Inventory.new()
var bag_ui: Control
var shop_ui: Control
var train_ui: Control
var dev_menu: Control
var god_mode := false   # dev menu: damage_hero does nothing
var quest_ui: Control
var chat_ui: Control
var chat_quiet := 0.0       # seconds until anyone in town may speak again
var talent_ui: Control
var smoulders := []   # Cinder Step: {tile, t, acc, dot} (T122); Burning Ground's floor too (T123)
var blows_due := []     # an ability's blows on their way: {t (s left), cast, m, mult, crit, main} (land_blow)
var strikes_due := []   # T141: Cleave's power move, its later strikes {id, t, gap, left, crit, foes: [[m, mult]]}
var tithe_acc := 0.0   # Blood Tithe's heal, carried between blows (T123)
var abilities
var feedback := Feedback.new()
var fx: Node2D   # fx.gd, made in _ready
var crew = Crew.new(self)   # crew.gd
var guard_yard = preload("res://guard_yard.gd").new(self)   # T129c: the barracks' yard, shut until leave
var trade_road = preload("res://trade_road.gd").new(self)   # trade_road.gd (T129a): the traders and the patrol
var stones = Stones.new(self)   # stones.gd (T124)
var landmarks = preload("res://landmarks.gd").new(self)   # landmarks.gd (T137): the landmark rooms' lore and chests
var sound := Sound.new()
var ability_buttons := {}
var talents = Talents.new()
var skills = Skills.new()
var quests = Quests.new()
var quest_with = null        # quest-giver NPC the hero is walking to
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
var see_through_mat: ShaderMaterial  # see_through.gdshader, shared by everything faded this frame
var boss_mat: ShaderMaterial    # T196: the same window through a boss, no bigger than the hero
var boss_veil := 0.0            # 0..1: how open it is
var hero_rim: Sprite2D          # and the pale rim round him while it is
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


# T131: the arms and grave goods over a Bones' or a sailor's body: the same frame of the overlay set, on a child
# made the first time (it shares the body's place and rising shader, and half its `tint`: a sea-green sailor's scarf
# still shows its own colour).
func show_arms(spr: Sprite2D, arms: String, tint: Color, a: String, dir: String, t: float, fps: float, loop: bool) -> void:
	var over := spr.get_node_or_null("Arms") as Sprite2D
	if over == null:
		over = Sprite2D.new()
		over.name = "Arms"
		over.use_parent_material = true
		spr.add_child(over)
	var half := tint.lerp(Color.WHITE, 0.5)
	over.self_modulate = spr.self_modulate * Color(half.r / tint.r, half.g / tint.g, half.b / tint.b)   # and the statuses' tint (stones.gd)
	show_frame(over, MonsterTypes.ARMS[arms]["set"], a, dir, t, fps, loop)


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


func add_floater(pos: Vector2, text: String, col: Color, pop := false) -> void:
	floaters.append({"pos": pos, "text": text, "col": col, "age": 0.0, "pop": pop})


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
	deck_root = Node2D.new()
	add_child(deck_root)
	shadow_root = CanvasGroup.new()
	shadow_root.fit_margin = 0.0
	shadow_root.clear_margin = 0.0
	add_child(shadow_root)
	laid_root = Node2D.new()
	add_child(laid_root)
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
	# T94b: the lookup is an imported resource (its .import is lossless: VRAM compression would blur the cube); an
	# exported build holds no PNG file to read, only the imported version
	light_mat.set_shader_parameter("palette_lut", PaletteLut)
	light_layer.add_child(light_rect)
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
	overlay.draw.connect(_draw_overlay)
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

	boat = Boat.new()
	boat.setup(self, layer)
	var ui_theme: Theme = preload("res://ui_theme.gd").build()   # stone and gold; a Control only inherits from a Control parent, so each panel gets it
	for p: Control in [bag_ui, talent_ui, shop_ui, train_ui, quest_ui, chat_ui, dev_menu, boat]:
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
	boat.close()
	hud.salt_panel.visible = false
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


# Merchant whose figure is under the screen point p, or null.
func shop_npc_at(p: Vector2):
	for n: Dictionary in npcs:
		if NPC_TYPES[n["kind"]].get("shop", false):
			if (grid_to_screen(n["draw"]) + Vector2(0, -45)).distance_to(p) < 55.0:
				return n
	return null


# Trainer whose figure is under the screen point p, or null (T121).
func train_npc_at(p: Vector2):
	for n: Dictionary in npcs:
		if NPC_TYPES[n["kind"]].get("train", "") != "":
			if (grid_to_screen(n["draw"]) + Vector2(0, -45)).distance_to(p) < 55.0:
				return n
	return null


# At a trainer: the Training panel (train_ui.gd) for his class's hero; another class hears one line (T121).
func open_trainer(n: Dictionary) -> void:
	var d: Vector2i = n["pos"] - player
	facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
	n["greet"] = beckons(n)
	n["anim_t"] = 0.0
	var teaches: String = NPC_TYPES[n["kind"]]["train"]
	if teaches != inv.hero_class:
		show_banner("%s: \"%s\"" % [n["name"], skills.Data.REFUSE[teaches]], true)
		return
	close_panels()
	train_ui.open(n["name"])


# Boatman whose figure is under the screen point p, or null (T100c).
func ferry_npc_at(p: Vector2):
	for n: Dictionary in npcs:
		if NPC_TYPES[n["kind"]].get("ferry", false):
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


# T182: only a figure with the greeting clip plays it (a guard's "Attack" is a blow: "beckons": false).
func beckons(n: Dictionary) -> bool:
	return NPC_TYPES[n["kind"]].get("beckons", true) and sprite_meta(n["set"], "Attack", n["face"]) != null


# Talking to the quest-giver: opens the conversation window (quest_ui.gd).
func talk_to_giver(n: Dictionary) -> void:
	var d: Vector2i = n["pos"] - player
	facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
	n["greet"] = beckons(n)
	n["anim_t"] = 0.0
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
	var d: Vector2i = n["pos"] - player
	facing = dir_name(Vector2i(signi(d.x), signi(d.y)))
	n["greet"] = beckons(n)
	n["anim_t"] = 0.0
	close_panels()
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
	return int(class_data()["hp"]) + inv.bonus_hp() + int(class_data().get("hp_per_level", 10)) * (inv.level - 1) + talents.bonus_hp()   # T123: HP a level by class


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


func load_map(id: String, at) -> void:
	strikes_due.clear()   # T141: a power move's later strikes stay behind
	blows_due.clear()
	fx.clear_trail()      # T160
	stop_step()           # T169: a salt read on the run
	var kept: Array = crew.keep()   # T139b: the Captain and the sailors that stood follow through a stair or a portal
	world.load_map(id, at)
	load_turns()
	crew.follow(kept)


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
	crew.tick(delta)
	for n: Dictionary in npcs:
		var pos: Vector2i = n["pos"]
		if cheb(pos - player) > AI_SLEEP and not n["kind"] in Crew.KINDS:   # T182: the crew never sleeps
			continue
		var nt: Dictionary = NPC_TYPES[n["kind"]]
		n["draw"] = (n["draw"] as Vector2).move_toward(Vector2(pos), delta * float(n["speed"]))
		var a := "Idle"
		var fps: float = nt.get("idle_fps", IDLE_FPS)
		var loop := true
		if chat_with == n and cheb(pos - player) <= Chatter.TALK_RANGE and chat_ui != null:
			# tapped: they turn to the hero and answer at once
			chat_with = null
			stand_here()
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
		if n["kind"] in Crew.KINDS:
			n["life"] -= delta
			if n["life"] <= 0.0 or hero_dead:
				remove_npc(n)
				continue
			var spr_t: Sprite2D = n["spr"]
			spr_t.modulate.a = clampf(n["life"] / 1.5, 0.0, 1.0) * 0.9 + 0.1 if n["life"] < 1.5 else 1.0
			a = "Hit" if crew.reels(n, delta) else update_thrall(n, delta)
			if a == "Hit":
				fps = FLINCH_FPS
				loop = false
			elif a == "Attack":
				fps = ATTACK_FPS * float(arms_of(n).get("swing", 1.0))
				loop = false
			elif a == "Run":
				fps = RUN_FPS if n["kind"] == "turned" else THRALL_RUN_FPS
			elif a == "Leap":      # T156: T155's 8 frames over the leap's time, once
				fps = 8.0 / Crew.LEAP_TIME
				loop = false
		elif n["kind"] == "sentry":
			n["shot_t"] -= delta
			if not n["busy"] and n["shot_t"] <= 0.0 and (n["draw"] as Vector2).distance_to(Vector2(pos)) < 0.05:
				var best = null
				var bd := int(n.get("reach", SENTRY_RANGE)) + 1     # T129a: a patrol's, near the road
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
		if n.has("road"):     # T129a
			a = trade_road.dress(n, a)
			if a == "Run":
				fps = trade_road.WALK_FPS
		if a != n["anim"]:
			n["anim"] = a
			n["anim_t"] = 0.0
		var held := minf(float(n.get("hold_t", 0.0)), delta) if a == "Hit" else 0.0
		if held > 0.0:
			n["hold_t"] -= held
		n["anim_t"] += delta - held
		var spr: Sprite2D = n["spr"]
		var clip: String = arms_of(n).get("clip", a) if a == "Attack" and n["kind"] == "turned" else crew.hit_clip(n) if a == "Hit" else a
		var prog := show_frame(spr, n["set"], clip, n["face"], n["anim_t"], fps, loop)
		if n.has("arms"):
			show_arms(spr, n["arms"], nt["tint"], clip, n["face"], n["anim_t"], fps, loop)
		var nudge: Vector2 = nt.get("nudge", Vector2.ZERO)
		if n.has("road"):
			nudge += n["road"]["side"]     # T183: each way its own side of the road
		if nudge != Vector2.ZERO:
			spr.offset += (grid_to_screen(n["draw"] + nudge) - grid_to_screen(n["draw"])) / spr.scale
		if n["greet"] and prog >= 1.0:
			n["greet"] = false
		if a == "Hit" and prog >= 1.0:
			n["flinch"] = false
		if n["busy"] and n["kind"] in Crew.KINDS:
			var tv = n["victim"]
			if not n["hit_done"] and prog >= crew.lands(n):
				n["hit_done"] = true
				if tv != null and tv["alive"] and n["kind"] == "turned":   # T130: the monster's own blows
					feedback.flash(tv["spr"], Color(1.2, 1.8, 1.4), monster_tint(tv))
					give_way(tv, n["draw"], 0.5, false)
					hurt_monster(tv, crew.turned_blow(n), false, turned_bar)
					crew.on_kill(tv)
				elif tv != null and tv["alive"]:
					var r := hero_roll(talents.thrall_mult() * float(n.get("mult", 1.0)) * float(arms_of(n).get("dmg", 1.0)))
					feedback.flash(tv["spr"], Color(1.2, 1.8, 1.4), monster_tint(tv))
					give_way(tv, n["draw"], 0.5, false)
					stones.on_hit("bind_drowned", tv, hurt_monster(tv, r[0], r[1], Color(0.6, 0.95, 0.8)))   # T124: the Captain's ring
					crew.on_kill(tv)   # T130
			if prog >= 1.0:
				n["busy"] = false
				n["victim"] = null
				n["shot_t"] = crew.rest(n)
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
		if n["kind"] in Crew.KINDS:
			spr.set_meta("lift", float(n.get("lift", 0.0)))      # T156: the crew's shadow stays on the floor
			if n.has("mtype"):
				spr.position += dart(n, n["mtype"], float(n["anim_t"]) * fps if a == "Attack" else -1.0, delta)
			if n.has("give"):
				ease_push(n, spr, delta)
	trade_road.tick(delta)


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
	if n.has("leap_t"):
		return "Leap"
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
	if arrived and path.is_empty() and crew.is_door(pos):   # T182: he gave way onto a door's tile: off it again
		var off: Vector2i = crew.free_tile_near(pos, 1)
		if off != pos:
			path.append(off)
	var cap = crew.captain() if n["kind"] == "turned" else null
	var leash := int(talents.Data.find("press_gang")["leash"])
	if arrived:
		if path.is_empty():
			var anchor := player      # the Captain keeps by the hero; his sailors go for the foes near him
			var keep := 2
			if cap != null:           # T130: the turned go for foes within their leash of him
				anchor = cap["pos"]
				if cheb(pos - anchor) <= leash:
					var td := 99
					for m: Dictionary in monsters:
						if m["alive"] and not m["dummy"] and cheb(m["pos"] - cap["pos"]) <= leash + 1 and cheb(m["pos"] - pos) < td:
							td = cheb(m["pos"] - pos)
							anchor = m["pos"]
							keep = 1
			if n["kind"] == "sailor":
				var fd := 99
				for m: Dictionary in monsters:
					if m["alive"] and not m["dummy"] and cheb(m["pos"] - player) <= 4 and cheb(m["pos"] - pos) < fd:
						fd = cheb(m["pos"] - pos)
						anchor = m["pos"]
						keep = 1
			if cheb(anchor - pos) > keep:
				var goal := anchor
				var bd := 999
				for dy in range(-1, 2):
					for dx in range(-1, 2):
						var t := anchor + Vector2i(dx, dy)
						if (dx != 0 or dy != 0) and crew.may_stand(t) and cheb(t - pos) < bd:
							bd = cheb(t - pos)
							goal = t
				if goal != anchor:
					var p: Array[Vector2i] = crew.path_round(pos, goal)
					if p.size() >= 2 and p.size() <= 40:
						path.assign(p.slice(1))
					elif cheb(player - pos) > 12:
						n["pos"] = goal      # lost: step out of the water beside the hero
						n["draw"] = Vector2(goal)
		if not path.is_empty():
			var next: Vector2i = path[0]
			# T130: a turned one never steps past its leash, and walks at half the monster's pace
			var strays: bool = cap != null and cheb(next - cap["pos"]) > leash and cheb(next - cap["pos"]) >= cheb(pos - cap["pos"])
			if crew.may_stand(next) and not strays:
				path.remove_at(0)
				n["face"] = dir_name(next - pos)
				var pace := THRALL_SPEED
				if n.has("mtype"):
					pace = 1.0 / (float(MonsterTypes.TYPES[n["mtype"]]["move"]) * float(talents.Data.find("press_gang")["step"]))
				n["speed"] = pace
				n["pos"] = next
			else:
				path.clear()
	return "Run" if not (n["draw"] as Vector2).distance_to(Vector2(n["pos"])) < 0.05 or not path.is_empty() else "Idle"


# Props and building columns in front of the hero get a soft round window
# (see_through.gdshader) centred on the hero, so the hero stays visible.
func update_prop_fade() -> void:
	for spr: Sprite2D in faded:
		if is_instance_valid(spr):
			spr.material = spr.get_meta(&"mat") if spr.has_meta(&"mat") else null      # (T192: a fall's own)
	faded.clear()
	if see_through_mat == null:
		see_through_mat = ShaderMaterial.new()
		see_through_mat.shader = SeeThroughShader
		see_through_mat.set_shader_parameter("outer", SEE_THROUGH_R)
	var hc := grid_to_screen(draw_grid)
	see_through_mat.set_shader_parameter("centre", hc + Vector2(0, GROUND_DROP - 44))
	var feet := hc.y + GROUND_DROP
	var body := hc + Vector2(0, GROUND_DROP - 44)
	var half := Edges.view(self).size * 0.5 + Vector2(160, 160)
	var view := Rect2(camera.position - half, half * 2.0)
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
	see_past_boss(body, feet)


# T196: a boss standing in front of the hero and over him wears the window too (a small, man-shaped one: he must still read
# as solid). Bosses only. It opens and shuts over SEE_BOSS["ease"], as his picture sways on and off the hero.
func see_past_boss(body: Vector2, feet: float) -> void:
	var over: Array = []
	var covers := false
	for m: Dictionary in monsters:
		var spr: Sprite2D = m["spr"]
		if not m["boss"] or not spr.visible or spr.position.y <= feet:
			continue
		over.append(spr)
		var pic := Rect2(spr.position + spr.offset * spr.scale, spr.region_rect.size * spr.scale)
		covers = covers or (m["alive"] and pic.intersects(Rect2(body - Vector2(14, 34), Vector2(28, 68))))
	boss_veil = move_toward(boss_veil, 1.0 if covers and not over.is_empty() else 0.0, get_process_delta_time() / float(SEE_BOSS["ease"]))
	show_rim(over)
	if over.is_empty() or boss_veil <= 0.0:
		return
	if boss_mat == null:
		boss_mat = ShaderMaterial.new()
		boss_mat.shader = SeeThroughShader
		boss_mat.set_shader_parameter("inner", SEE_BOSS["inner"])
		boss_mat.set_shader_parameter("outer", SEE_BOSS["outer"])
		boss_mat.set_shader_parameter("tall", SEE_BOSS["tall"])
	boss_mat.set_shader_parameter("centre", body)
	boss_mat.set_shader_parameter("min_alpha", lerpf(1.0, SEE_BOSS["min_alpha"], boss_veil))
	for spr: Sprite2D in over:
		spr.material = boss_mat
		faded.append(spr)


# The thin pale rim round the hero while a boss covers him (rim.gdshader; owner, 2026-12-26), as open as the window: a copy of his picture that sorts just in
# front of the bosses over him, so his whole outline is seen, also where their fur is solid.
func show_rim(over: Array) -> void:
	var on := boss_veil > 0.0 and not over.is_empty() and hero.visible and hero.texture != null and hero.self_modulate.a > 0.01 and not hero_dead
	if hero_rim == null:
		if not on:
			return
		hero_rim = Sprite2D.new()
		hero_rim.material = ShaderMaterial.new()
		(hero_rim.material as ShaderMaterial).shader = RimShader
		actors.add_child(hero_rim)
	hero_rim.visible = on
	if not on:
		return
	for prop: String in Fx.HERO_LOOK:
		hero_rim.set(prop, hero.get(prop))
	var y := hero.position.y
	for spr: Sprite2D in over:
		y = maxf(y, spr.position.y + 0.5)
	hero_rim.position = Vector2(hero.position.x, y)
	hero_rim.offset = hero.offset + (hero.position - hero_rim.position).rotated(-hero.rotation) / hero.scale
	var size := hero.texture.get_size()
	var r := hero.region_rect
	var mat := hero_rim.material as ShaderMaterial
	mat.set_shader_parameter("frame", Vector4(r.position.x / size.x, r.position.y / size.y, r.end.x / size.x, r.end.y / size.y))
	mat.set_shader_parameter("much", boss_veil)


func spawn_monster(type_id: String, p: Vector2i, summoned := false, appear := false, force_elite := false, elite_chance := -1.0) -> Dictionary:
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
	if mt.has("arms"):   # T131: by its tile, so it is the same Bones each time its sector or floor is built
		m["arms"] = mt["arms"][int(tile_rand(p) * (mt["arms"] as Array).size())]
		m["dmg_mult"] = float(arms_of(m)["dmg"])
	if elite_chance >= 0.0:
		m["elite_chance"] = elite_chance   # T66: a spawn list's own chance
	if not summoned:
		roll_elite(m, force_elite)
	monsters.append(m)
	return m


# Makes an ordinary monster an elite (see MonsterTypes.ELITE), or back to normal.
func roll_elite(m: Dictionary, force := false) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	var E: Dictionary = MonsterTypes.ELITE
	var ok: bool = not m["boss"] and not m["summoned"] and not m["dummy"] and cheb(m["home"] - markers.get("S", Vector2i(-999, -999))) >= int(E["min_town"])
	var elite: bool = force or (ok and randf() < float(m.get("elite_chance", map_def.get("elite_chance", E["chance"]))))   # T73: a floor's own
	m["elite"] = elite
	m["maxhp"] = int(round(int(mt["hp"]) * (float(E["hp"]) if elite else 1.0)))
	m["hp"] = m["maxhp"]
	m["scale"] = float(mt["scale"]) * (float(E["scale"]) if elite else 1.0)
	var et: Color = Color.WHITE.lerp(E["tint"], float(E["rare_tint"])) if mt.has("elite_set") else E["tint"]   # T138: its detail shows
	m["tint"] = (mt["tint"] * et) if elite else mt["tint"]
	m["dmg_mult"] = (float(E["dmg"]) if elite else 1.0) * float(arms_of(m).get("dmg", 1.0))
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
			close_panels()
			return
	if event is InputEventMouseButton and event.pressed and not hero_dead:
		tap_world(get_global_mouse_position())


# A tap at the world point `p`: a townsperson, a monster, a door or the ground.
func tap_world(p: Vector2) -> void:
	attack_target = null
	chat_with = null
	trade_with = null    # T182: a tap lets go of everyone tapped before
	train_with = null
	quest_with = null
	ferry_with = ferry_npc_at(p)
	if ferry_with != null:
		target = ferry_with["pos"]
		return
	trade_with = shop_npc_at(p)
	if trade_with != null:
		target = trade_with["pos"]
		return
	train_with = train_npc_at(p)
	if train_with != null:
		target = train_with["pos"]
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
	var tw := create_tween()
	step_tw = tw
	tw.tween_property(self, "draw_grid", Vector2(player), STEP_TIME * Vector2(step).length())
	tw.finished.connect(func(): moving = false)


# T158, T169: ends the step (or slide) under way: its tween would draw him on toward a tile he is no longer bound for.
func stop_step() -> void:
	for tw: Tween in [step_tw, slide_tw]:
		if tw != null and tw.is_valid():
			tw.kill()
	step_tw = null
	slide_tw = null
	moving = false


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
	trade_with = null
	train_with = null
	ferry_with = null
	quest_with = null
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
	trade_with = null
	train_with = null
	ferry_with = null
	quest_with = null
	chat_with = null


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
	elif trade_with != null:
		var tw: Dictionary = trade_with
		if cheb(tw["pos"] - player) <= TRADE_RANGE:
			trade_with = null
			stand_here()
			open_shop(tw)
			return
		target = tw["pos"]
		var route := path_to(player, target)
		if (route.size() < 2 or not tile_free(route[1])) and crew.way_through(target, route) == player:
			trade_with = null      # can't get there
			stand_here()
			return
	elif train_with != null:
		var trw: Dictionary = train_with
		if cheb(trw["pos"] - player) <= TRADE_RANGE:
			train_with = null
			stand_here()
			open_trainer(trw)
			return
		target = trw["pos"]
		var troute := path_to(player, target)
		if (troute.size() < 2 or not tile_free(troute[1])) and crew.way_through(target, troute) == player:
			train_with = null
			stand_here()
			return
	elif ferry_with != null:
		var fw: Dictionary = ferry_with
		if cheb(fw["pos"] - player) <= TRADE_RANGE:
			ferry_with = null
			stand_here()
			var fd: Vector2i = fw["pos"] - player
			facing = dir_name(Vector2i(signi(fd.x), signi(fd.y)))
			boat.open(fw)
			return
		target = fw["pos"]
		var froute := path_to(player, target)
		if (froute.size() < 2 or not tile_free(froute[1])) and crew.way_through(target, froute) == player:
			ferry_with = null
			stand_here()
			return
	elif quest_with != null:
		var qw: Dictionary = quest_with
		if cheb(qw["pos"] - player) <= TRADE_RANGE:
			quest_with = null
			stand_here()
			talk_to_giver(qw)
			return
		target = qw["pos"]
		var qroute := path_to(player, target)
		if (qroute.size() < 2 or not tile_free(qroute[1])) and crew.way_through(target, qroute) == player:
			quest_with = null
			stand_here()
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


# The tint a monster should rest at (elite tint, boss enrage glow).
func monster_tint(m: Dictionary) -> Color:
	var own: Color = m["tint"]
	if m.get("enraged", false):
		own = own.lerp(MonsterTypes.ENRAGED["col"], float(MonsterTypes.ENRAGED["much"]))   # T196: his own colour, reddened
	return own * Color(0.7, 1.0, 0.6) if has_dot(m, "rot") else own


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
	feedback.flash(m["spr"], Color(1.8, 1.8, 1.8), monster_tint(m))
	hold_blow()
	give_way(m, draw_grid, 1.3 if r[1] else 1.0)
	var dealt := hurt_monster(m, r[0], r[1])
	stones.on_hit("strike", m, dealt)   # T124: the Strike's stone; Den Mother's Fang leeches
	stones.leech(dealt * float(Items.ITEMS.get(inv.equipped["weapon"], {}).get("leech", 0.0)))


# His clip holds still on a blow (update_hero makes the time up again).
func hold_blow() -> void:
	if anim == "Attack" and hold_t <= 0.0:
		hold_t = BLOW_HOLD


# A struck foe gives: pushed and tilted away from `from` (a grid place) and back, `k` how hard; a boss barely. Only its
# picture (update_monster_anim): it stays on its tile, and a wind-up under way goes on.
func give_way(m: Dictionary, from: Vector2, k := 1.0, held := true) -> void:
	if not held and m.get("flinch", false):
		return      # the crew's small push does not cut short the flinch from a blow of the hero's
	var d := grid_to_screen(m["draw"]) - grid_to_screen(from)
	if d.length() < 1.0:
		d = Vector2(1, 0)
	push(m, d.normalized() * k * (0.45 if m["boss"] else 1.0))
	if held and not m["biting"]:   # the crew's many small blows push but do not hold
		m["hold_t"] = BLOW_HOLD
		if m["alive"] and not m["boss"] and not m["appearing"] and faces(m, from) and sprite_meta(monster_set(m), "Hit", m["face"]) != null:
			m["flinch"] = true
			m["give_soft"] = true
			if m["anim"] == "Hit" and float(m["anim_t"]) > 0.15:   # struck again as he comes up: thrown back anew
				m["anim_t"] = 0.0


# The push itself, for a foe or one of the crew (crew.struck); `ease_push` plays it.
func push(m: Dictionary, by: Vector2) -> void:
	m["give"] = by
	m["give_t"] = 0.0
	m["flinch"] = false
	m["give_soft"] = false


# There at once, held with the blow, eased back; a killed foe stays pushed.
func ease_push(m: Dictionary, spr: Sprite2D, delta: float, alive := true) -> void:
	m["give_t"] += delta
	var back := 1.0 - smoothstep(BLOW_HOLD, GIVE_TIME, float(m["give_t"]))
	spr.position += (m["give"] as Vector2) * (FLINCH_PX if m["give_soft"] else GIVE_PX) * (back if alive else 1.0)
	spr.rotation = 0.0 if m["give_soft"] else (m["give"] as Vector2).x * GIVE_LEAN * back
	if back <= 0.0 and alive:
		m.erase("give")


# A foe's body draws back as it gathers and, where its claw falls short of the hero on the next tile (BITES `reach`), darts the
# rest of the way as it strikes, then settles back, its shadow with it. `f` is the frame its clip is at (-1: not striking).
# Cut short it slides back; killed, it lies where it was.
func dart(n: Dictionary, type: String, f: float, delta: float, alive := true) -> Vector2:
	var how = MonsterTypes.BITES.get(MonsterTypes.TYPES[type].get("set", "fox"))
	if how == null:
		return Vector2.ZERO
	var by: Vector2 = n.get("dart", Vector2.ZERO)
	if not alive:
		return by
	if f < 0.0:
		by = by.move_toward(Vector2.ZERO, DART_BACK * delta)
	else:
		var way := ahead(n["face"])
		var sc := float(n.get("scale", (n["spr"] as Sprite2D).scale.y))     # its own size, not the wind-up's
		var gap: float = (TILE_W if absf(way.x) < 0.1 or absf(way.y) < 0.1 else TILE_W * 0.7071) - HERO_NEAR     # a tile off on the screen, in the ground's px
		var far := clampf(gap + float(how.get("past", 0.0)) - float(how["reach"]) * sc, 0.0, DART_MOST)
		var back := float(how["gather"])
		var land := float(how["land"])
		by = way * lerpf(0.0 if how.get("keyed", false) else -DRAW_BACK * sc * smoothstep(0.0, back, f), far, smoothstep(back, land, f)) * (1.0 - smoothstep(land + 1.0, land + 8.0, f))
	n["dart"] = by
	return by


# The dark under a foe's feet. A broad, flat one (`blob`, px: the crab's shell hid the common one) has its own, which stays
# under its body wherever that goes: pushed, darting, or skidding in its Hit frames (`skid`, px back a frame).
func foot_shade(ci: CanvasItem, n: Dictionary, type: String) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[type]
	var spr: Sprite2D = n["spr"]
	var sc := float(n.get("scale", spr.scale.y))
	if mt.has("blob"):
		var at := spr.position + Vector2(0, float(n.get("lift", 0.0)))
		if n["anim"] == "Hit":
			var skid: Array = mt["skid"]
			at -= ahead(n["face"]) * float(skid[mini(int(float(n["anim_t"]) * FLINCH_FPS), skid.size() - 1)]) * sc
		ci.draw_set_transform(at, 0.0, Vector2(1.0, 0.6))
		ci.draw_circle(Vector2.ZERO, float(mt["blob"]) * sc, Color(0, 0, 0, 0.2))
		ci.draw_circle(Vector2.ZERO, float(mt["blob"]) * 0.88 * sc, Color(0, 0, 0, 0.28))
	else:
		ci.draw_set_transform(grid_to_screen(n["draw"]) + n.get("dart", Vector2.ZERO), 0.0, Vector2(1.0, 0.5))
		ci.draw_circle(Vector2.ZERO, 26.0 * sc, Color(0, 0, 0, 0.35))
	ci.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


# One tile's way on the screen for a face ("090"), foreshortened as the ground is.
func ahead(face: String) -> Vector2:
	var a := deg_to_rad(float(face))
	return Vector2(sin(a), -cos(a) * TILE_H / TILE_W)


# Whether he has `from` before him or beside him: a flinch throws him backwards, so struck from behind he only leans.
func faces(m: Dictionary, from: Vector2) -> bool:
	var d := grid_to_screen(from) - grid_to_screen(m["draw"])
	return d.length() < 1.0 or d.normalized().dot(ahead(m["face"]).normalized()) > -0.2


# The set a monster draws (T138: an elite its kind's rare render, where it has one).
func monster_set(m: Dictionary) -> String:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	return mt.get("elite_set", mt.get("set", "fox")) if m["elite"] else mt.get("set", "fox")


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


func hurt_monster(m: Dictionary, dmg: int, crit: bool, col := Color(1.0, 0.9, 0.3), pop := false) -> int:
	if not m["alive"]:
		return 0
	if float(m.get("mark_t", 0.0)) > 0.0 and not m.get("raw", false):   # Bitter Mark (T122): more from every source
		dmg = maxi(1, roundi(dmg * (1.0 + float(m["mark_more"]))))
	if float(m.get("mark_t", 0.0)) > 0.0 and talents.blood_tithe() and not hero_dead:   # T123: the marked foe's blood heals you
		tithe_acc += dmg * float(talents.Data.find("blood_tithe")["heal"]) * skills.heal_factor()
		var healed := int(tithe_acc)
		if healed > 0:
			tithe_acc -= healed
			hero_hp = mini(max_hp(), hero_hp + healed)
	m["hp"] -= dmg
	m["engaged"] = true
	add_floater(grid_to_screen(Vector2(m["pos"])) + Vector2(0, -100), "-%d%s" % [dmg, "!" if crit else ""],
		Color(1.0, 0.55, 0.2) if crit else col, pop or crit)
	if m["hp"] <= 0:
		kill_monster(m)
		if attack_target == m:
			attack_target = null
			stand_here()
	return dmg   # what was dealt (T124: the stones ride it)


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
		bt["engaged"] = true
		give_way(bt, draw_grid, 0.6)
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
	feedback.flash(m["spr"], Color(1.6, 0.8, 0.3) if fire else Color(1.8, 1.8, 1.8), monster_tint(m))
	give_way(m, draw_grid, 1.4 if r[1] or id in ["sunder", "shoulder_rush"] else 1.0)
	var dealt := hurt_monster(m, r[0], r[1], Color(1.0, 0.6, 0.2) if fire else Color(1.0, 1.0, 1.0), true)
	stones.on_hit(id, m, dealt, float(cast["stone"]))   # T124: the ring's stones ride every hit
	if id == "salt_charm" and talents.marsh_rot() and m["alive"]:
		var rd: Dictionary = talents.Data.find("marsh_rot")
		add_dot(m, "rot", r[0] * float(rd["rot"]), float(rd["rot_time"]))
	if id == "cleave" and talents.deep_cut() and m["alive"]:   # T123: the riders on a hit
		var dc: Dictionary = talents.Data.find("deep_cut")
		add_dot(m, "bleed", r[0] * float(dc["dot"]), float(dc["time"]))
	if id == "firebolt" and b["main"] and talents.searing_mark() and m["alive"]:
		var sm: Dictionary = talents.Data.find("searing_mark")
		add_dot(m, "burn", r[0] * float(sm["dot"]), float(sm["time"]))
	if id == "flashfire" and talents.backdraft() and m["alive"]:
		throw_back(m)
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


# Backdraft (T123): a foe Flashfire hits is thrown a tile away from the hero (if that tile is free) and dazed.
func throw_back(m: Dictionary) -> void:
	var d: Vector2i = m["pos"] - player
	var to: Vector2i = m["pos"] + Vector2i(signi(d.x), signi(d.y))
	if d != Vector2i.ZERO and tile_free(to):
		m["pos"] = to
	m["stun_t"] = maxf(float(m.get("stun_t", 0.0)), float(talents.Data.find("backdraft")["stun"]))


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


func remove_npc(n: Dictionary) -> void:
	(n["spr"] as Node).queue_free()
	npcs.erase(n)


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
	var was := hero_body_set + hero_weapon_set
	hero_body_set = HeroLook.body_set(inv)
	hero_weapon_set = HeroLook.weapon_set(inv)
	if hero_body_set + hero_weapon_set != was:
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
		clear_thralls()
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
		var by := d.normalized() if d.length() > 1.0 else -ahead(facing).normalized()
		hero_give_from = give_now()
		hero_give = (hero_give_from + by * (1.0 if full else HERO_GIVE_SOFT)).limit_length(1.0)
		hero_give_t = 0.0
		hero_reels = false
		hero_lean = RUN_LEAN if anim == "Run" else GIVE_LEAN
	if full and anim == "Run":   # T199: struck as he runs his legs check for a moment, then hurry on (update_hero); his way and his pace do not
		hold_t = BLOW_HOLD
	if full and not attacking and cast_t <= 0.0 and not moving and (from == NOWHERE or faces({"draw": draw_grid, "face": facing}, from)):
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
	if map_id != "saltmere":   # T69: death anywhere wakes you on Saltmere's plaza; nothing else is lost
		load_map("saltmere", "S")
		return
	player = markers["S"]
	target = player
	draw_grid = Vector2(player)
	moving = false
	anim_time = 0.0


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
	for set_id: String in [hero_body_set, hero_weapon_set]:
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
		fps = HERO_RUN_FPS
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
	if hero_weapon_set != "" and hero.visible:
		show_frame(hero_weapon, hero_weapon_set, anim, seen, anim_time, fps, loop)
	else:
		hero_weapon.visible = false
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


# ---------------------------------------------------------------- monsters

func kill_monster(m: Dictionary, loot := true) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	sound.play("death_" + str(mt.get("sound", m["type"])), m["pos"])     # T138: "sound" reuses another kind's
	m["alive"] = false
	stones.clear(m)   # T124: no chill or tint on a corpse
	if loot and not hero_dead:
		abilities.add_power(int(class_data()["power_max"]))
		if skills.knows("spoils_of_war"):   # T121: a kill heals 4% of max HP
			hero_hp = mini(max_hp(), hero_hp + roundi(max_hp() * float(skills.Data.find("spoils_of_war")["heal"])))
		if talents.creeping_blight() and has_dot(m):   # T123: what was left of its dots creeps on
			creep(m)
		stones.burst(m)   # T124: a scorched foe bursts
		if skills.knows("tithe_of_the_dead") and (m.get("dot_kill", false) or has_dot(m) or float(m.get("salt_t", 0.0)) > 0.0):
			var tod: Dictionary = skills.Data.find("tithe_of_the_dead")   # T121: dead under rot or the mark
			hero_hp = mini(max_hp(), hero_hp + roundi(max_hp() * float(tod["hp"])))
			hero_mp = mini(max_mp(), hero_mp + int(tod["mp"]))
	m["biting"] = false
	m["cast"] = null
	m["engaged"] = false
	m["respawn_t"] = respawn_secs(m)
	m["corpse_t"] = CORPSE_TIME
	if is_same(attack_target, m):
		attack_target = null
		stand_here()
	if loot:
		drop_loot(m)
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
		door_shut = player   # T169: the exit may open under him
		if map_def.has("boss_respawn"):    # T70: the kill time is saved; the chamber stays empty until it is up
			inv.boss_kills[map_id] = floor_clock()
			inv.save()
		show_banner("%s has fallen! A way out opens." % mt["name"].get_slice(",", 0))
	if loot:   # T170: after the banners above, so "Quest complete" follows them
		quest_event("kill", m["type"])
		if m["boss"]:
			quest_event("boss", m["type"])


# ---------------------------------------------------------------- loot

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
			drops.append({"id": pool[randi() % pool.size()], "gold": 0})
		elif e.has("stone"):   # T124: one of the six at that grade
			drops.append({"id": stones.roll(str(e["stone"])), "gold": 0})
	var sg: int = stones.elite_grade(m["type"]) if m["elite"] else -1
	if sg >= 0 and randf() < Stones.Data.ELITE_STONE:   # T124: an elite's extra roll may be a stone, one grade up
		drops.append({"id": stones.roll(Stones.Data.GRADES[sg]), "gold": 0})
	elif m["elite"]:
		var order: Array = ["common", "magic", "rare"]
		var low := 2
		for e: Dictionary in Items.LOOT.get(m["type"], []):
			if e.has("one_of"):
				for id: String in e["one_of"]:
					low = mini(low, order.find(Items.ITEMS[id]["rarity"]))
		var tier: String = order[mini(low + 1, 2)]
		var pool: Array = []
		for id: String in Items.ITEMS:
			if Items.ITEMS[id]["rarity"] == tier and Items.ITEMS[id]["slot"] not in ["potion", "tonic", "stone"]:
				pool.append(id)
		if not pool.is_empty():
			drops.append({"id": pool[randi() % pool.size()], "gold": 0})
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


# T70: seconds until a killed monster returns: a listed one its list's; a boss never (-1); a floor's own number
# ("floor_respawn": 180 s underground) for the rest; else its kind's.
func respawn_secs(m: Dictionary) -> float:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	if m.has("area"):
		return float((m["area"] as Dictionary)["respawn"])
	if m["boss"]:
		return -1.0
	return float(map_def.get("floor_respawn", mt["respawn"]))


# T70: the clock the floors and boss chambers keep (real seconds; `floor_skew` moves it in tests).
func floor_clock() -> float:
	return Time.get_unix_time_from_system() + floor_skew


# T70: leaving a floor files its monsters by map id (alive or dead, time left) for FLOOR_MEMORY seconds.
func remember_floor() -> void:
	if not map_def.has("floor_respawn"):
		return
	var mons := {}
	# T170: what was remembered of sectors not walked into this visit still stands, its timers run on
	var old: Dictionary = floor_memory.get(map_id, {})
	if not old.is_empty() and floor_clock() - float(old["t"]) <= FLOOR_MEMORY:
		for tile: Vector2i in old["mons"]:
			mons[tile] = aged(old["mons"][tile], floor_clock() - float(old["t"]))
	# and those put aside with their sectors (world.gd free_sector), healed as they would come back
	for sec: Dictionary in world.sectors.values():
		for sp: Dictionary in sec.get("spawns", []):
			var m = sp.get("m")
			if m != null and m.has("spawn_tile") and not m["summoned"]:
				mons[m["spawn_tile"]] = aged(m, world.clock - float(sp["at"]))
				if m["alive"]:
					mons[m["spawn_tile"]]["hp"] = m["maxhp"]
	for m: Dictionary in monsters:
		if m.has("spawn_tile") and not m["summoned"]:
			mons[m["spawn_tile"]] = aged(m, 0.0)
	floor_memory[map_id] = {"t": floor_clock(), "mons": mons}


# A monster's state as a floor keeps it: no sprite, its timers `gone` seconds on.
func aged(m: Dictionary, gone: float) -> Dictionary:
	var c := m.duplicate()
	c.erase("spr")
	c["respawn_t"] = float(c["respawn_t"]) - gone
	c["corpse_t"] = float(c["corpse_t"]) - gone
	return c


# T70: a monster made at its spawn tile takes what the floor remembered of it (world.gd build_monsters).
func recall_monster(m: Dictionary, tile: Vector2i) -> void:
	var mem: Dictionary = floor_memory.get(map_id, {})
	if mem.is_empty():
		return
	var away: float = floor_clock() - float(mem["t"])
	if away > FLOOR_MEMORY:
		floor_memory.erase(map_id)
		return
	if not (mem["mons"] as Dictionary).has(tile):
		return
	var old: Dictionary = mem["mons"][tile]
	for k in ["elite", "maxhp", "hp", "tint", "scale", "xp_mult", "dmg_mult", "alive"]:
		m[k] = old[k]
	m["respawn_t"] = float(old["respawn_t"]) - away
	m["corpse_t"] = float(old["corpse_t"]) - away
	var spr: Sprite2D = m["spr"]
	spr.scale = Vector2.ONE * float(m["scale"])
	spr.modulate = m["tint"]


func revive_monster(m: Dictionary) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	if m.has("area"):   # T66: a listed monster returns on another free tile of its area, away from the hero
		var t: Vector2i = world.pick_area_tile(m)
		if t == world.NO_SECTOR:
			m["respawn_t"] = 2.0
			return
		m["home"] = t
	m["alive"] = true
	m["homing"] = false
	m["dots"] = []
	m["mark_t"] = 0.0
	m["salt_t"] = 0.0
	stones.clear(m)
	m.erase("give")
	m.erase("dart")
	roll_elite(m)
	m["pos"] = m["home"]
	m["draw"] = Vector2(m["home"])
	m["biting"] = false
	m["tell_t"] = 0.0
	m["atk_t"] = 1.0
	m["appearing"] = true


# Gives up the chase: walk home and heal up. Bosses also reset their fight.
# `homing` (update_monsters) keeps it from turning back until it is within half its leash of home: re-engaged at
# once (the hero beside it, a hit, the Captain's roar), a foe past its leash healed to full every frame and could
# not be killed (builds.gd's Drowned Lord, the boss dragged across the arena by the Captain's taunt).
func disengage(m: Dictionary) -> void:
	m["engaged"] = false
	m["homing"] = true
	m["hp"] = m["maxhp"]
	if m["boss"]:
		m["cast"] = null
		m["biting"] = false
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
	var time := float(arms_of(m)["tell"]) if arms_of(m).has("tell") else float(mt.get("tell", T["boss_time"] if m["boss"] else T["time"]))
	m["swing"] = time / (time + float(T["longer"]))   # the clip slows with it, so the blow still lands at the wind-up's end
	time += float(T["longer"])
	gather(m, time)
	m["tell_t"] = time
	m["biting"] = true
	m["bite_done"] = true   # the animation plays from the wind-up; the bite comes at its end
	m["anim_t"] = 0.0
	m["face"] = dir_name(Vector2i(signi(d.x), signi(d.y)))
	m["tell_for"] = time
	feedback.tells += 1
	show_tell(m)


# T196: the warning, at its moment of the wind-up: a warm glow over the foe's own colour that rises until the blow, and a
# little growth with it (feedback.gd). Faint for a foe whose body says it (BITES "keyed"), stronger for the rest;
# an enraged boss, red already, has his own (ENRAGED).
func show_tell(m: Dictionary) -> void:
	var T: Dictionary = MonsterTypes.TELL
	var keyed: bool = (m.get("bite", {}) as Dictionary).get("keyed", false)
	var glow: Color = MonsterTypes.ENRAGED["glow"] if m.get("enraged", false) else T["faint"] if keyed else T["strong"]
	feedback.tell(m["spr"], 1.0 - float(m["tell_t"]) / float(m["tell_for"]), monster_tint(m), glow, float(m["scale"]), float(T["scale"]))


# A blow that lands in `time` seconds: how the foe's clip is to be played for it (BITES; the Bones' by their weapon's row in ARMS).
func gather(m: Dictionary, time: float) -> void:
	var how: Dictionary = arms_of(m) if m.has("arms") else MonsterTypes.BITES.get(MonsterTypes.TYPES[m["type"]].get("set", "fox"), {})
	if not how.has("gather"):
		m.erase("bite")
	else:
		m["bite"] = {"gather": float(how["gather"]), "land": float(how["land"]), "home": float(how["home"]), "time": time, "keyed": how.get("keyed", false)}


# The frame of its clip a foe is at, `t` seconds after it began to gather: drawn back and held, then the strike, landing as it hurts.
func bite_frame(b: Dictionary, t: float, total: int) -> float:
	var wind: float = b["time"] - (b["land"] - b["gather"]) / ATTACK_FPS
	if t < wind:
		if b["keyed"]:
			return b["gather"] * minf(1.0, t / (wind * GATHER_KEYED))
		var u := minf(1.0, t / (wind * GATHER))
		return b["gather"] * (1.0 - (1.0 - u) * (1.0 - u))
	if t < b["time"]:
		return b["gather"] + (t - wind) * ATTACK_FPS
	return b["land"] + (t - b["time"]) / b["home"] * (total - b["land"])


# How far it leans, seen from the side: back over the whole wind-up, so the held pose still loads; a little past upright as it lands.
func bite_lean(m: Dictionary) -> float:
	var b: Dictionary = m["bite"]
	if b["keyed"]:
		return 0.0
	var t: float = m["anim_t"]
	var wind: float = b["time"] - (b["land"] - b["gather"]) / ATTACK_FPS
	var back := smoothstep(0.0, wind, t) if t < wind else lerpf(1.0, -0.4, smoothstep(wind, b["time"], t)) if t < b["time"] else -0.4 * (1.0 - smoothstep(0.0, b["home"], t - b["time"]))
	return -ahead(m["face"]).x * DRAW_LEAN * back


func resolve_tell(m: Dictionary) -> void:
	var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
	m["atk_t"] = float(mt["attack"]) * float(arms_of(m).get("attack", 1.0)) * (BOSS_ENRAGE_SPEED if m["enraged"] else 1.0) * stones.slow(m)   # T124: chill
	if m.get("aim") != null:
		crew.bite(m)     # a crew member took the blow (crew.gd)
		return
	if not hero_dead and cheb(player - m["pos"]) <= 1:
		monster_bite(m)
	elif not hero_dead:
		add_floater(grid_to_screen(Vector2(player)) + Vector2(0, -100), "miss", Color(0.7, 0.7, 0.7))


func monster_bite(m: Dictionary) -> void:
	if hero_dead or cheb(player - m["pos"]) > 1:
		return
	var dmg: Array = MonsterTypes.TYPES[m["type"]]["dmg"]
	var bite := int(round(randi_range(dmg[0], dmg[1]) * float(m["dmg_mult"])))
	damage_hero(bite, Color(1.0, 0.3, 0.3), m["draw"])
	if abilities.skin_active() and talents.thorned_skin() and m["alive"]:   # T123: half the bite back
		feedback.flash(m["spr"], Color(1.6, 1.6, 1.8), monster_tint(m))
		fx.thorns(m)   # T126
		hurt_monster(m, maxi(1, roundi(bite * float(talents.Data.find("thorned_skin")["back"]))), false, Color(0.75, 0.8, 0.9))
	if abilities.ward_active() and talents.burning_ward() and m["alive"]:
		var fire := int(hero_roll(float(talents.Data.find("burning_ward")["fire"]))[0])   # T123: 30% of a hit
		feedback.flash(m["spr"], Color(1.6, 0.8, 0.3), monster_tint(m))
		hurt_monster(m, fire, false, Color(1.0, 0.5, 0.15))


# Bitter Mark's salt (T122): a quarter of a hit a second while the mark lasts (Lingering Salt: a quarter longer,
# T181: m["salt_t"]); its blows are not marked twice.
func tick_mark(m: Dictionary, delta: float) -> void:
	var dt := clampf(float(m.get("salt_t", 0.0)), 0.0, delta)
	m["mark_t"] = float(m.get("mark_t", 0.0)) - delta
	m["salt_t"] = float(m.get("salt_t", 0.0)) - delta
	m["mark_acc"] = float(m.get("mark_acc", 0.0)) + float(m["mark_dps"]) * dt
	var whole := int(m["mark_acc"])
	m["mark_acc"] -= whole
	if whole > 0:
		m["raw"] = true
		m["salt_ride"] = int(m.get("salt_ride", 0)) + hurt_monster(m, whole, false, Color(0.5, 0.75, 1.0))
		m["raw"] = false
	m["salt_ride_t"] = float(m.get("salt_ride_t", 0.0)) + delta
	if float(m["salt_ride_t"]) >= 1.0:   # T124: the ring's stones ride the salt once a second
		m["salt_ride_t"] = 0.0
		var ride := int(m.get("salt_ride", 0))
		m["salt_ride"] = 0
		stones.on_hit("bitter_mark", m, ride)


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
		s["acc"] += hit * float(s.get("dot", 0.25)) * dt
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
				hurt_monster(m, whole, false, Color(1.0, 0.5, 0.15))
				m["raw"] = false
	smoulders = keep


# Damage over time (T123): one list a monster, m["dots"] = [{kind, dps, t, acc}]: Marsh Rot's rot (T50), Deep
# Cut's bleed, Searing Mark's burn. Lingering Salt makes each last a quarter longer at the same damage a second.
const DOT_COLOURS := {"rot": Color(0.5, 0.85, 0.35), "bleed": Color(0.85, 0.2, 0.2), "burn": Color(1.0, 0.5, 0.15),
	"poison": Color(0.75, 0.9, 0.25), "scorch": Color(1.0, 0.42, 0.1)}   # T124: the stones' poison and scorch


func add_dot(m: Dictionary, kind: String, total: float, secs: float) -> void:
	total *= stones.resist(m, kind)   # T124: the dead never poison or bleed; fire beasts scorch half
	if total <= 0.0:
		return
	if not m.has("dots"):
		m["dots"] = []
	m["dots"].append({"kind": kind, "dps": total / secs, "t": secs * skills.dot_factor(), "acc": 0.0})


func has_dot(m: Dictionary, kind := "") -> bool:
	for d: Dictionary in m.get("dots", []):
		if float(d["t"]) > 0.0 and (kind == "" or d["kind"] == kind):
			return true
	return false


# A dot kill is the hero's (hurt_monster -> kill_monster).
func tick_dots(m: Dictionary, delta: float) -> void:
	var dots: Array = m["dots"]
	for d: Dictionary in dots.duplicate():
		if not m["alive"]:
			break
		var dt := minf(delta, float(d["t"]))
		d["t"] = float(d["t"]) - delta
		d["acc"] = float(d["acc"]) + float(d["dps"]) * dt
		var whole := int(d["acc"])
		d["acc"] = float(d["acc"]) - whole
		if whole > 0:
			m["dot_kill"] = true    # Tithe of the Dead reads it in kill_monster (T121)
			hurt_monster(m, whole, false, DOT_COLOURS.get(d["kind"], DOT_COLOURS["rot"]))
			m["dot_kill"] = false
	if m["alive"]:
		m["dots"] = dots.filter(func(d): return float(d["t"]) > 0.0)
		m["spr"].modulate = monster_tint(m)


# Creeping Blight (T123): a foe dying under your damage over time passes what was left of it to the two nearest
# foes within 2 tiles.
func creep(m: Dictionary) -> void:
	var cb: Dictionary = talents.Data.find("creeping_blight")
	var near := monsters.filter(func(o): return o["alive"] and not is_same(o, m) and cheb(o["pos"] - m["pos"]) <= int(cb["range"]))
	near.sort_custom(func(a, b): return cheb(a["pos"] - m["pos"]) < cheb(b["pos"] - m["pos"]))
	fx.creep(m, near.slice(0, int(cb["count"])))   # T126: the rot creeping on
	for o: Dictionary in near.slice(0, int(cb["count"])):
		if not o.has("dots"):
			o["dots"] = []
		for d: Dictionary in m["dots"]:
			# T181: the dead take no poison or bleed, and poison keeps to its five doses
			if float(d["t"]) > 0.0 and stones.resist(o, d["kind"]) > 0.0 \
					and (d["kind"] != "poison" or stones.doses(o) < int(stones.Data.STONES["toadstone"]["doses"])):
				o["dots"].append({"kind": d["kind"], "dps": d["dps"], "t": d["t"], "acc": 0.0})
		o["engaged"] = true


func update_monsters(delta: float) -> void:
	tick_smoulders(delta)
	tick_strikes(delta)   # T141
	tick_blows(delta)
	stones.tick(delta)   # T124: the barrier, the leech cap
	world.clock += delta    # T60b: a freed sector's dead count down by it
	for m: Dictionary in monsters:
		var mt: Dictionary = MonsterTypes.TYPES[m["type"]]
		if not m["alive"]:
			m["corpse_t"] -= delta
			m["respawn_t"] -= delta
			if m["summoned"] or m.get("dev", false):   # dev-menu spawns (T38) never revive
				if m["corpse_t"] <= 0.0:
					m["remove"] = true
			# T181: nothing comes back within 8 tiles of the hero, it waits (a listed one picks its own tile away from him)
			elif map_def.get("respawns", true) and respawn_secs(m) >= 0.0 and m["respawn_t"] <= 0.0 and tile_free(m["home"]) \
					and (m.has("area") or cheb(m["home"] - player) > 8):
				revive_monster(m)
			if m["tell_t"] > 0.0:      # killed in the middle of it
				m["tell_t"] = 0.0
				feedback.tell_over(m["spr"], monster_tint(m), float(m["scale"]))
			update_monster_anim(m, delta)
			continue
		stones.tick_monster(m, delta)   # T124: chill and freeze clocks, the statuses' tint
		if m["dummy"]:
			update_monster_anim(m, delta)   # gym dummies only stand
			continue
		if not (m.get("dots", []) as Array).is_empty():
			tick_dots(m, delta)
			if not m["alive"]:
				continue
		if float(m.get("mark_t", 0.0)) > 0.0 or float(m.get("salt_t", 0.0)) > 0.0:
			tick_mark(m, delta)
			if not m["alive"]:
				continue
		if not m["engaged"] and cheb(m["pos"] - player) > AI_SLEEP:
			continue   # far away: don't think until the hero comes near
		if m.get("flinch", false) and (m["anim"] != "Hit" or float(m["anim_t"]) < FLINCH_STOP):
			m["speed"] = maxf(float(m["speed"]), (m["draw"] as Vector2).distance_to(Vector2(m["pos"])) / maxf(float(m["move_t"]), 0.1))
		else:
			m["draw"] = (m["draw"] as Vector2).move_toward(Vector2(m["pos"]), delta * float(m["speed"]))
		if m["appearing"]:
			update_monster_anim(m, delta)
			continue
		m["move_t"] -= delta
		m["atk_t"] -= delta
		if float(m.get("taunt_t", 0.0)) > 0.0:
			m["taunt_t"] -= delta
		if float(m.get("slow_t", 0.0)) > 0.0:
			m["slow_t"] -= delta
		var pos: Vector2i = m["pos"]
		m["aim"] = crew.aim_for(m)    # the Captain's taunt, or a crew member in reach (crew.gd); else the hero
		var at: Vector2i = player if m["aim"] == null else m["aim"]["pos"]
		var d: Vector2i = at - pos
		var dist := cheb(d)
		if m["tell_t"] > 0.0:
			m["tell_t"] -= delta
			if m["tell_t"] > 0.0:
				show_tell(m)
			else:
				feedback.tell_over(m["spr"], monster_tint(m), float(m["scale"]))
				resolve_tell(m)
			update_monster_anim(m, delta)
			continue
		if float(m.get("stun_t", 0.0)) > 0.0:
			m["stun_t"] -= delta   # stunned (a wind-up already begun finishes)
			update_monster_anim(m, delta)
			continue
		var leash := int(map_def.get("leash", LEASH))
		if m.get("homing", false):   # gave up the chase (disengage): home first, whoever hits it or stands by
			m["engaged"] = false
			m["taunt_t"] = 0.0
			if cheb(pos - m["home"]) <= leash / 2:
				m["homing"] = false
		if m["engaged"] and (hero_dead or cheb(pos - m["home"]) > leash or dist > int(mt["aggro"]) + 6):
			disengage(m)
		if m["boss"] and update_boss(m, delta):
			update_monster_anim(m, delta)
			continue
		var homing: bool = m.get("homing", false)
		if not hero_dead and dist <= 1 and not homing:
			if not m["engaged"]:
				sound.play("cry_" + str(mt.get("sound", m["type"])), pos)
			m["engaged"] = true
			if m["atk_t"] <= 0.0 and not m["biting"]:
				start_tell(m, d)
		elif not m["biting"]:
			if not m["engaged"] and not hero_dead and not homing and dist <= int(mt["aggro"]):
				var p := path_to(pos, player)
				if p.size() >= 2 and p.size() - 1 <= int(mt["aggro"]) + 4:
					m["engaged"] = true
					sound.play("cry_" + str(mt.get("sound", m["type"])), pos)
			var goal: Vector2i = at if m["engaged"] else m["home"]
			if m["move_t"] <= 0.0 and pos != goal:
				var mv := float(mt["move"]) * (2.0 if float(m.get("slow_t", 0.0)) > 0.0 else 1.0) * stones.slow(m)   # the hands' slow; chill (T124)
				m["move_t"] = mv
				var path := path_to(pos, goal)
				if path.size() >= 2 and tile_free(path[1]):
					var s: Vector2i = path[1] - pos
					m["face"] = dir_name(s)
					m["pos"] = path[1]
					m["speed"] = 1.0 / mv
					m["move_t"] = mv * Vector2(s).length()   # a diagonal is 1.41 tiles and takes as much longer, as the hero's does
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
	var who := str(mt["name"]).get_slice(",", 0)   # T181: each boss's own name in its lines
	if not m["called_cubs"] and frac <= 0.5:
		m["called_cubs"] = true
		summon_cubs(m)
		show_banner("Vael calls the hollow young!" if m["type"] == "hollow_mother" else "%s calls her cubs!" % who, true)
	if not m["enraged"] and frac <= 0.25:
		m["enraged"] = true
		(m["spr"] as Sprite2D).modulate = monster_tint(m)
		show_banner("%s is enraged!" % who, true)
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
	m["biting"] = true
	m["bite_done"] = true  # play the attack animation without an extra bite
	m["swing"] = 1.0
	m["anim_t"] = 0.0
	gather(m, BOSS_CAST_TIME)
	m["bite"]["home"] = 16.0 / ATTACK_FPS   # slow to rise from it
	m["next_cast"] = "firefall" if kind == "slam" else "slam"
	m["cast_cd"] = BOSS_CAST_GAP_ENRAGED if m["enraged"] else BOSS_CAST_GAP
	var d: Vector2i = player - m["pos"]
	if d != Vector2i.ZERO:
		m["face"] = dir_name(Vector2i(signi(d.x), signi(d.y)))
	show_banner("%s rears up — get clear!" % str(MonsterTypes.TYPES[m["type"]]["name"]).get_slice(",", 0) if kind == "slam" else "Embers rain down — move!", true)


func resolve_cast(m: Dictionary, c: Dictionary) -> void:
	m["cast"] = null
	var tiles: Array[Vector2i] = c["tiles"]
	flashes.append({"tiles": tiles, "age": 0.0})
	if player in tiles:
		damage_hero(BOSS_SLAM_DMG if c["kind"] == "slam" else BOSS_FIREFALL_DMG, Color(1.0, 0.55, 0.1), m["draw"])


func summon_cubs(boss: Dictionary) -> void:
	var placed := 0
	for r in range(2, 4):
		for dy in range(-r, r + 1):
			for dx in range(-r, r + 1):
				if placed >= 3 or maxi(absi(dx), absi(dy)) != r:
					continue
				var t: Vector2i = boss["pos"] + Vector2i(dx, dy)
				if (dx + dy) % 2 == 0 and tile_free(t):
					var cub := spawn_monster("pup" if boss["type"] == "hollow_mother" else "cub", t, true, true)
					cub["engaged"] = true
					placed += 1


func update_monster_anim(m: Dictionary, delta: float) -> void:
	var spr: Sprite2D = m["spr"]
	var a := "Idle"
	var loop := true
	var fps := IDLE_FPS
	var going := (m["draw"] as Vector2).distance_to(Vector2(m["pos"])) > 0.05
	if not m["alive"]:
		a = "Death"
		loop = false
		fps = DEATH_FPS
		if m.get("give_t", 1.0) == 0.0:   # killed by the blow itself: the whole push
			m["give_soft"] = false
	elif m["appearing"]:
		a = "Appear"
		loop = false
		fps = APPEAR_FPS
	elif m["biting"]:
		a = "Attack"
		loop = false
		fps = ATTACK_FPS * float(arms_of(m).get("swing", 1.0)) * float(m.get("swing", 1.0))
	elif m.get("flinch", false) and not (going and m["anim"] == "Hit" and float(m["anim_t"]) >= FLINCH_STOP):
		a = "Hit"
		loop = false
		fps = FLINCH_FPS
	elif going:
		a = "Run"
		fps = RUN_FPS
		m["flinch"] = false
	if a != m["anim"]:
		m["anim"] = a
		m["anim_t"] = 0.0
	var held := minf(float(m.get("hold_t", 0.0)), delta) if a != "Death" and a != "Attack" else 0.0   # still on a blow
	if held > 0.0:
		m["hold_t"] -= held
	m["anim_t"] += delta - held
	var set_id := monster_set(m)
	if a == "Appear" and get_tex(set_id, "Appear", m["face"]) == null:
		m["appearing"] = false   # sets without a rise-from-the-ground animation just pop in
		a = "Idle"
		m["anim"] = a
	var clip: String = arms_of(m).get("clip", a) if a == "Attack" else a   # T131: the greatsword's own swing
	var at: float = m["anim_t"]
	if a == "Attack" and m.has("bite"):
		var meta = sprite_meta(set_id, clip, m["face"])
		at = (bite_frame(m["bite"], at, meta[2] if meta != null else 16) + 0.001) / fps
	var prog := show_frame(spr, set_id, clip, m["face"], at, fps, loop)
	if m.has("arms"):
		show_arms(spr, m["arms"], m["tint"], clip, m["face"], at, fps, loop)
	if a == "Appear" and prog >= 1.0:
		m["appearing"] = false
	if a == "Hit" and prog >= 1.0:
		m["flinch"] = false
	if a == "Attack":
		m["flinch"] = false
		if not m["bite_done"] and prog >= 0.5:
			m["bite_done"] = true
			monster_bite(m)
		if prog >= 1.0:
			m["biting"] = false
	spr.position = grid_to_screen(m["draw"]) + Vector2(0, GROUND_DROP) + dart(m, m["type"], at * fps if a == "Attack" else -1.0, delta, m["alive"])
	spr.rotation = bite_lean(m) if a == "Attack" and m.has("bite") else 0.0
	if m.has("give"):   # give_way
		ease_push(m, spr, delta, m["alive"])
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
	if train_ui.visible:
		var tnear := false
		for n: Dictionary in npcs:
			if NPC_TYPES[n["kind"]].get("train", "") != "" and cheb(n["pos"] - player) <= TRADE_LEAVE:
				tnear = true
		if not tnear or hero_dead:
			train_ui.visible = false
	if boat.visible:
		var bnear := false
		for n: Dictionary in npcs:
			if n == boat.npc and cheb(n["pos"] - player) <= TRADE_LEAVE:
				bnear = true
		if not bnear or hero_dead:
			boat.close()
	if quest_ui.visible:
		var qnear := false
		for n: Dictionary in npcs:
			if NPC_TYPES[n["kind"]].get("quest", "") != "" and cheb(n["pos"] - player) <= TRADE_LEAVE:
				qnear = true
		if not qnear or hero_dead:
			quest_ui.close()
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
	update_monsters(delta)
	update_npcs(delta)
	update_floaters(delta)
	if hero_dead:
		dead_time += delta
		if dead_time > HERO_RESPAWN:
			respawn_hero()
	elif not attacking and not moving:
		decide_hero_action()
		if outside.taking:
			return
	camera.position = grid_to_screen(draw_grid)
	world.update_sectors()     # T60: blocks, props and shadows only round the hero
	update_hero(delta)
	sync_actor_shadows()
	update_ui(delta)
	fx.tick(delta)
	landmarks.tick()
	update_lights()
	sound.follow(map_id, map_def, player, map_def.get("day_night", false) and daynight.lamps_on())
	update_prop_fade()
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


func update_lights() -> void:
	var amb: Color = daynight.ambient() if map_def.get("day_night", false) else map_def.get("ambient", Color.WHITE)
	var grade: Dictionary = map_def.get("grade", {})
	light_mat.set_shader_parameter("saturation", grade.get("saturation", 1.0))
	light_mat.set_shader_parameter("contrast", grade.get("contrast", 1.0))
	light_mat.set_shader_parameter("brightness", grade.get("brightness", 1.0))
	var gt: Color = grade.get("tint", Color.WHITE)
	light_mat.set_shader_parameter("tint", Vector3(gt.r, gt.g, gt.b))
	light_mat.set_shader_parameter("vignette", grade.get("vignette", 0.0))
	light_mat.set_shader_parameter("palette", inv.palette)
	daynight.fade_glows(lamp_glows if map_def.get("day_night", false) else [])
	var daylight := amb.r >= 0.99 and amb.g >= 0.99 and amb.b >= 0.99
	var xf := get_viewport().get_canvas_transform()
	var vs := get_viewport().get_visible_rect().size
	var now := Time.get_ticks_msec() / 1000.0
	var ls := PackedVector4Array()
	var cs := PackedVector4Array()
	var pool := [0.0]   # T146: a light's warm pool on the stone round it (lighting.gdshader: colors[i].a), set round a call
	var add := func(world: Vector2, radius: float, strength: float, col: Color) -> void:
		var p: Vector2 = xf * world
		radius *= camera.zoom.x     # T128: the still is taken zoomed out
		if daylight or ls.size() >= MAX_LIGHTS or p.x < -radius or p.y < -radius or p.x > vs.x + radius or p.y > vs.y + radius:
			return
		ls.append(Vector4(p.x, p.y, radius, strength))
		cs.append(Vector4(col.r, col.g, col.b, pool[0]))
	# The hero's light first so it is never dropped.
	add.call(grid_to_screen(draw_grid) + Vector2(0, -20), 360.0, 1.0, Color(1.0, 0.88, 0.7))
	fx.add_lights(add)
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
	var stair: Array = map_def.get("stair_light", [])   # T146: the way down lit: [colour, radius, strength, pool]
	for p: Dictionary in portals:
		if portal_marked(p) and (cleared or not p.get("needs_clear", false)):
			if stair.is_empty():
				add.call(grid_to_screen(Vector2(p["tile"])), 200.0, 0.9, p["color"])
			else:   # on the door's arch, up-screen of the stair's floor tile
				pool[0] = float(stair[3])
				add.call(grid_to_screen(Vector2(p["tile"])) + Vector2(0, -56), float(stair[1]), float(stair[2]), stair[0])
				pool[0] = 0.0
	var tl: Array = map_def.get("torch_light", [Color(1.0, 0.7, 0.4), 280.0, 0.95])   # T136: a floor's own torchlight
	for tc: Dictionary in torches:
		var tf := 0.85 + 0.1 * sin(now * 13.0 + tc["phase"]) + 0.05 * sin(now * 7.3 + tc["phase"] * 2.0)
		pool[0] = float(map_def.get("torch_pool", 0.0)) * tf   # T146: the stone round the sconce lit warm
		add.call(tc["pos"], float(tl[1]), float(tl[2]) * tf, tl[0])
		pool[0] = 0.0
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
	var gc: Color = map_def.get("glow_light", Color(1.0, 0.45, 0.12))
	var gp: float = map_def.get("glow_power", 1.0)       # T146: the Cinder Galleries' seams red through the dark
	var sh: Array = map_def.get("shimmer", [Color(0.55, 0.8, 0.85), 0.3])
	for g: Dictionary in glows:
		var ph: float = g["phase"]
		if g.get("shim", false):   # T146: the water throwing a faint moving shimmer on the stone round it
			var w := 0.55 + 0.45 * sin(now * 2.1 + ph) * sin(now * 1.3 + ph * 1.7)
			add.call(grid_to_screen(Vector2(g["tile"])) + Vector2(14.0 * sin(now * 0.9 + ph), 6.0 * cos(now * 0.7 + ph)), 150.0, float(sh[1]) * w, sh[0])
			continue
		var fl := 0.8 + 0.2 * sin(now * 7.0 + ph) * sin(now * 2.3 + ph)
		var big: bool = g["vent"]
		add.call(grid_to_screen(Vector2(g["tile"])), 220.0 if big else 120.0, (0.9 if big else 0.55) * fl * gp, gc)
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


# Per-frame effects on the ground: embers, loot, portals, telegraphs, shadows, target.
func draw_fx(ci: CanvasItem) -> void:
	if ground.is_empty():
		return
	var centre := grid_to_screen(draw_grid)
	var now_s := Time.get_ticks_msec() / 1000.0
	for g: Dictionary in glows:
		if g.get("shim", false):
			continue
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
		if not portal_marked(p) or (p.get("needs_clear", false) and not cleared):
			continue
		var pc := grid_to_screen(Vector2(p["tile"]))
		if absf(pc.x - centre.x) > 760 or absf(pc.y - centre.y) > 460:
			continue     # T60: only portals on screen
		var col: Color = p["color"]
		if p.get("stair", false):    # T70: no ring; a flight of steps going down (>) or up (<)
			for i in 4:
				var sp := diamond(pc + Vector2(0, (6 * i - 10) * (1 if p.get("down", true) else -1)), 0.5 - 0.09 * i)
				ci.draw_colored_polygon(sp, Color(col, 0.30 + 0.12 * i))
			continue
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
		if n.has("mtype"):     # T130: a turned one, as the foe it was
			foot_shade(ci, n, n["mtype"])
			continue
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
		foot_shade(ci, m, m["type"])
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
	var view_c := grid_to_screen(draw_grid)
	var half := Edges.view(self).size * 0.5
	for p: Dictionary in portals:
		if not portal_marked(p) or (p.get("needs_clear", false) and not cleared):
			continue
		if p.get("stair", false) and cheb(p["tile"] - player) > STAIR_LABEL:
			continue     # T70: a stair names itself only close by
		var pc := grid_to_screen(Vector2(p["tile"])) + Vector2(-120, -70)
		if absf(pc.x + 120 - view_c.x) > half.x + 160 or absf(pc.y + 70 - view_c.y) > half.y + 140:
			continue     # T60: only labels on screen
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
	for n: Dictionary in crew.turned():   # T130: a turned one's draining bar, its name in the same colour
		var tc := grid_to_screen(n["draw"]) + Vector2(0, -110 * float((n["spr"] as Sprite2D).scale.y))
		overlay.draw_string_outline(font, tc + Vector2(-80, -6), n["name"], HORIZONTAL_ALIGNMENT_CENTER, 160, 15, 4, Color.BLACK)
		overlay.draw_string(font, tc + Vector2(-80, -6), n["name"], HORIZONTAL_ALIGNMENT_CENTER, 160, 15, turned_bar)
		overlay.draw_rect(Rect2(tc + Vector2(-28, 0), Vector2(56, 7)), Color(0.1, 0.1, 0.1))
		overlay.draw_rect(Rect2(tc + Vector2(-28, 0), Vector2(56 * clampf(float(n["hp"]) / float(n["hp_max"]), 0.0, 1.0), 7)), turned_bar)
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
