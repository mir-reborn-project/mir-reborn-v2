# Building interiors: one shared template (T27). Each LIST entry is a door in Saltmere; build(id)
# makes the map definition for the room behind it. The room is the building's own footprint in
# tiles, so inside and outside agree. The look is the inn's (copied, not shared: the inn entry
# in maps.gd does not change). Every door is on the south face; the portal is the step one tile
# south of the door, and leaving puts the hero one tile south of the step (or at "out").
#
# LIST fields: kind, name, x0 y0 x1 y1 (footprint, inclusive), door, step (Saltmere tiles),
# optional "out" (where the hero stands after leaving, when step + (0, 1) is not walkable),
# optional "door_x": the interior's door column when it isn't door x - x0 (T89 moved the L-shaped
# townhouses' doors one tile left, not their interiors); optional "island": no way to its step on foot (T100b: the
# lighthouse, reached by T100c's boat).
#
# T100b: the lighthouse. Its door is a portal into its storey, the tower's own 6 x 6, square with rounded corners (its
# corner tiles are wall), where a stair winds up round a central stone column ("Z", the 3x3 structure lhstair from
# tools/render_props3d.py) from its foot on the east walk ("U", a portal) into the light room (light_room(), the map
# "lighthouse_top"): the lamp and its lens in the middle, the glazing round it (gen_tiles.py lantern), the hatch the
# stair comes up through ("D", a portal down to "Q", beside the stair's foot). Mir's way: no climb on screen.

const TOWN := Vector2i(88, 176)      # where the town stands in the province (the same as Maps.TOWN)

const LIST := {
	"cottage_west": {"kind": "cottage", "name": "Netmender's Cottage", "x0": 7 + TOWN.x, "y0": 57 + TOWN.y, "x1": 12 + TOWN.x, "y1": 63 + TOWN.y,
		"door": Vector2i(9, 63) + TOWN, "step": Vector2i(9, 64) + TOWN},
	"cottage_east": {"kind": "cottage", "name": "Saltcooper's Cottage", "x0": 52 + TOWN.x, "y0": 55 + TOWN.y, "x1": 57 + TOWN.x, "y1": 61 + TOWN.y,
		"door": Vector2i(54, 61) + TOWN, "step": Vector2i(54, 62) + TOWN},
	# the rampart runs along the tile south of the farmhouse step: leave to the west of it
	"farmhouse": {"kind": "cottage", "name": "Hollowfield Farmhouse", "x0": 33 + TOWN.x, "y0": 36 + TOWN.y, "x1": 38 + TOWN.x, "y1": 41 + TOWN.y,
		"door": Vector2i(35, 41) + TOWN, "step": Vector2i(35, 42) + TOWN, "out": Vector2i(34, 42) + TOWN},
	"townhouse_north": {"kind": "townhouse", "name": "Chandler's Townhouse", "x0": 7 + TOWN.x, "y0": 44 + TOWN.y, "x1": 13 + TOWN.x, "y1": 51 + TOWN.y,
		"door": Vector2i(9, 51) + TOWN, "step": Vector2i(9, 52) + TOWN, "door_x": 3},
	"townhouse_south": {"kind": "townhouse", "name": "Ropewalker's Townhouse", "x0": 46 + TOWN.x, "y0": 44 + TOWN.y, "x1": 52 + TOWN.x, "y1": 51 + TOWN.y,
		"door": Vector2i(48, 51) + TOWN, "step": Vector2i(48, 52) + TOWN, "door_x": 3},
	"warehouse_north": {"kind": "warehouse", "name": "Harbour Warehouse", "x0": 27 + TOWN.x, "y0": 44 + TOWN.y, "x1": 36 + TOWN.x, "y1": 51 + TOWN.y,
		"door": Vector2i(32, 51) + TOWN, "step": Vector2i(32, 52) + TOWN},
	"warehouse_south": {"kind": "warehouse", "name": "Tallow Store", "x0": 54 + TOWN.x, "y0": 44 + TOWN.y, "x1": 57 + TOWN.x, "y1": 51 + TOWN.y,
		"door": Vector2i(56, 51) + TOWN, "step": Vector2i(56, 52) + TOWN},
	"lighthouse": {"kind": "lighthouse", "name": "The Lighthouse", "x0": 67 + TOWN.x, "y0": 76 + TOWN.y, "x1": 72 + TOWN.x, "y1": 81 + TOWN.y,
		"door": Vector2i(69, 81) + TOWN, "step": Vector2i(69, 82) + TOWN, "island": true},
}


# T167: what each building's walls are, as its outside is built (owner: "The lath plastered timer house will not be the
# same as a massive lighthouse at its base"). Metres: "thick" the outer walls, "partition" the walls within; "side" the
# far and near walls' face. The Tarred Gull's are in maps.gd (0.28: two storeys of heavy frame).
const WALLS := {
	"cottage": {"thick": 0.2, "partition": 0.12, "side": "plaster_side"},       # one storey: lath and plaster between posts
	"townhouse": {"thick": 0.25, "partition": 0.12, "side": "plaster_side"},    # two storeys, heavier posts; lath partitions
	"warehouse": {"thick": 0.3, "partition": 0.12, "side": "plaster_side"},     # a big frame, boarded over at the foot
	"lighthouse": {"thick": 1.5, "partition": 0.12, "side": "stone_side"},      # the foot of a rubble stone tower
}


# Where the hero stands in Saltmere after leaving interior `id`.
static func exit_tile(id: String) -> Vector2i:
	var e: Dictionary = LIST[id]
	return e.get("out", (e["step"] as Vector2i) + Vector2i(0, 1))


# A ring of walls around a w x d floor. Far walls (west column, north row) are tall "P", near
# walls (east column, south row) low "e". The exit "X" is in the south wall under the door,
# the start "S" on the floor tile just inside it, and the room is furnished for `kind`.
# door_x is the door's column counted from the footprint's west edge (door x - x0). Returns rows.
static func interior_rows(w: int, d: int, door_x: int, kind: String) -> Array:
	var grid: Array = []
	for y in range(d + 2):
		var row: Array = []
		for x in range(w + 2):
			if y == 0 or x == 0:
				row.append("P")
			elif y == d + 1 or x == w + 1:
				row.append("e")
			else:
				row.append(".")
		grid.append(row)
	var dx := door_x + 1
	grid[d + 1][dx] = "X"
	grid[d][dx] = "S"
	if kind == "cottage":
		_furnish_cottage(grid, w, d)
	elif kind == "townhouse":
		_furnish_townhouse(grid, w, d, dx)
	elif kind == "warehouse":
		_furnish_warehouse(grid, w, d, dx)
	elif kind == "lighthouse":
		_furnish_lighthouse(grid, w, d)
	var rows: Array = []
	for r: Array in grid:
		rows.append("".join(r))
	return rows


# What the furniture adds besides blocks: the rug, the fire and the lights.
static func glow(kind: String, w: int, d: int, door_x: int = 0) -> Dictionary:
	if kind == "townhouse":
		var ty := 5
		return {
			"fixed_decals": [{"kind": "rug", "at": Vector2(3.5, ty + 0.5)}],
			"fires": [{"at": Vector2(0.85, ty + 0.5), "lift": 30, "size": 1.7}],
			"lights": [
				{"tile": Vector2i(1, ty + 1), "lift": 40, "radius": 330.0, "strength": 1.2},     # the hearth
				{"tile": Vector2i(6, 2), "lift": 52, "radius": 140.0, "strength": 0.45},         # a candle in the back room
			],
		}
	if kind == "lighthouse":
		# a lantern on the wall by the stair's foot, grey daylight from a slit window at the back
		return {"lights": [
			{"tile": Vector2i(5, 3), "lift": 90, "radius": 400.0, "strength": 1.15},
			{"tile": Vector2i(2, 1), "lift": 80, "radius": 220.0, "strength": 0.4},
		]}
	if kind == "warehouse":
		# one dim lantern beside the door
		return {"lights": [{"tile": Vector2i(door_x + 2, d - 1), "lift": 50, "radius": 220.0, "strength": 0.55}]}
	if kind == "cottage":
		var hy := 3
		return {
			"fixed_decals": [{"kind": "rug", "at": Vector2(2.7, hy + 0.5)}],
			"fires": [{"at": Vector2(0.85, hy + 0.5), "lift": 30, "size": 1.7}],
			"lights": [
				{"tile": Vector2i(1, hy + 1), "lift": 40, "radius": 330.0, "strength": 1.2},     # the hearth
				{"tile": Vector2i(5, hy + 1), "lift": 52, "radius": 140.0, "strength": 0.45},    # a candle on the table
			],
		}
	return {}


# Cottage: hearth on the west wall, bed along the north wall with a chest at its foot, a table with a
# bench and a chair, a wall shelf, two kegs/crates. Anchored to the north-west corner so the
# 6 x 7 and 6 x 6 floors both fit.
static func _furnish_cottage(grid: Array, w: int, d: int) -> void:
	var hy := 3
	grid[hy][1] = "H"
	grid[hy + 1][1] = "H"
	grid[1][2] = "B"
	grid[1][3] = "B"
	grid[1][4] = "t"
	grid[1][w] = "d"
	grid[hy + 1][5] = "T"
	grid[hy + 2][5] = "T"
	grid[hy + 1][4] = "N"
	grid[hy + 2][4] = "N"
	grid[hy + 1][w] = "w"
	grid[d][1] = "k"
	grid[d][w] = "k"


# Townhouse: a low partition across the floor at about two-thirds depth with a 1-tile gap in the
# door's column. Front room (south): hearth on the west wall, table with a bench and a chair.
# Back room (north): bed along the north wall, chest at its foot, wall shelf.
static func _furnish_townhouse(grid: Array, w: int, d: int, dx: int) -> void:
	var py := 3
	for x in range(1, w + 1):
		if x != dx:
			grid[py][x] = "e"
	grid[1][2] = "B"
	grid[1][3] = "B"
	grid[1][4] = "t"
	grid[1][w] = "d"
	var hy := 5
	grid[hy][1] = "H"
	grid[hy + 1][1] = "H"
	grid[hy][w - 1] = "T"
	grid[hy + 1][w - 1] = "T"
	grid[hy][w - 2] = "N"
	grid[hy + 1][w - 2] = "N"
	grid[hy][w] = "w"
	grid[d][1] = "k"
	grid[d][w] = "k"


# Warehouse: kegs, crates and racks in a row along the north wall and (10-wide only) down the
# west wall, an aisle down the door's column to the far wall. (1, 1) stays free.
static func _furnish_warehouse(grid: Array, w: int, d: int, dx: int) -> void:
	var north := ["R", "R", "k", "R", "k", "R", "R", "k", "k", "R"]
	for x in range(2, w + 1):
		if x != dx:
			grid[1][x] = north[(x - 2) % north.size()]
	if d >= 8 and w >= 8:
		for y in range(3, d - 1):
			if y != 5:
				grid[y][1] = "k" if y % 2 == 1 else "R"
		for y in [3, 4]:
			grid[y][w] = "k"


# T100b: the lighthouse's storey. Its corner tiles are wall (the tower's rounded corners); the stair's 3x3 stands in the
# middle (half a tile back from it: the walk in front is two tiles wide), its foot on the east walk ("U"), "Q" beside it
# where the hero comes down; casks of lamp oil against the back walls.
static func _furnish_lighthouse(grid: Array, w: int, d: int) -> void:
	grid[1][1] = "P"
	grid[1][w] = "P"
	grid[d][1] = "P"
	grid[d][w] = "e"
	for y in range(2, 5):
		for x in range(2, 5):
			grid[y][x] = "Z"
	grid[3][5] = "U"
	grid[4][5] = "Q"
	grid[1][2] = "b"
	grid[2][1] = "b"


# T100b: the light room at the top of the tower: a 5 x 5 floor, its corners cut (the lantern is six-sided), glazing
# round it (the far walls tall, the near ones its iron parapet alone, as every interior's near walls are low), the lamp
# and its lens on their pedestal in the middle ("L"), the hatch the stair comes up through in front ("D").
static func light_room() -> Dictionary:
	var rows := [
		"PPPPPPP",
		"PP...Pe",
		"P.....e",
		"P..L..e",
		"P.....e",
		"PPDS.ee",
		"Peeeeee",
	]
	return {
		"name": "The Light Room",
		"ambience": "shore_day",
		"ambience_night": "shore_night",
		"theme": "saltmere",
		"ambient": Color(0.5, 0.52, 0.56),
		"respawns": false,
		"default_ground": "planks",
		"ground": {".": "planks"},
		"ground_span": {"planks": 2.0},
		"splat": {"relief": {"planks": 0.2}, "rigid": ["planks"], "wall_shadow": 0.6},
		"grade": {"saturation": 0.85, "contrast": 1.1, "brightness": 1.0, "tint": Color(0.98, 1.0, 1.04), "vignette": 0.5},
		"blocks": {
			"P": {"top": "stone_top", "side": "glazing_side", "h": 125, "thick": 0.15},
			"e": {"top": "stone_top", "side": "lantern_low", "h": 16, "thick": 0.15},
		},
		"props": {"L": "lens"},
		"structures": {},
		"npcs": {},
		"fixed_decals": [{"kind": "hatch", "at": Vector2(2, 5)}],
		"fires": [{"at": Vector2(3, 3), "lift": 78, "size": 0.7}],
		"lights": [{"tile": Vector2i(3, 3), "lift": 80, "radius": 420.0, "strength": 1.5}],
		"portals": {
			"D": {"to": "lighthouse", "at": "Q", "label": "The stair down", "color": Color(1.0, 0.8, 0.45)},
		},
		"rows": rows,
	}


static func build(id: String) -> Dictionary:
	if id == "lighthouse_top":
		return light_room()
	var e: Dictionary = LIST[id]
	var w: int = e["x1"] - e["x0"] + 1
	var d: int = e["y1"] - e["y0"] + 1
	var door_x: int = e.get("door_x", (e["door"] as Vector2i).x - int(e["x0"]))
	var rows := interior_rows(w, d, door_x, e["kind"])
	var wall: Dictionary = WALLS[e["kind"]]
	var def := {
		"name": e["name"],
		"ambience": "indoor",
		"theme": "saltmere",
		"ambient": Color(0.36, 0.3, 0.25),
		"respawns": false,
		"default_ground": "planks",
		"ground": {".": "planks"},
		"ground_span": {"planks": 2.0},
		"splat": {"relief": {"planks": 0.2}, "rigid": ["planks"], "wall_shadow": 0.6},
		"grade": {"saturation": 0.9, "contrast": 1.1, "brightness": 1.0, "tint": Color(1.08, 0.98, 0.84), "vignette": 0.5},
		"blocks": {
			"P": {"top": "stone_top", "side": wall["side"], "h": 125, "thick": wall["thick"], "partition": wall["partition"]},
			"e": {"top": "stone_top", "side": wall["side"], "h": 16, "thick": wall["thick"], "partition": wall["partition"]},
		},
		"props": {"s": "shelf", "k": ["barrel", "crates", "goods"], "R": "rack", "d": "wallshelf", "t": "chest", "w": "chair", "o": "stool"},
		"structures": {"B": "bed", "T": "table", "N": "bench", "H": "hearth", "C": "counter", "D": "counter"},
		"npcs": {},
		"fixed_decals": [],
		"fires": [],
		"lights": [],
		"portals": {
			"X": {"to": "saltmere", "at": exit_tile(id), "label": "Saltmere", "color": Color(1.0, 0.8, 0.45)},
		},
		"rows": rows,
	}
	if e["kind"] == "lighthouse":
		def["props"]["b"] = "barrel"
		def["structures"]["Z"] = "lhstair"
		def["free_standing"] = ["lhstair"]     # the stair fades only where it is over the hero (world.gd build_structure)
		def["portals"]["U"] = {"to": "lighthouse_top", "at": "S", "label": "The light room", "color": Color(1.0, 0.8, 0.45),
			"over": Rect2i(2, 2, 3, 3)}    # T182: a tap on the stair's picture climbs it
	def.merge(glow(e["kind"], w, d, door_x + 1), true)
	return def
