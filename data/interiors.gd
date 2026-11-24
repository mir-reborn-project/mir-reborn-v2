# Building interiors: one shared template (T27). Each LIST entry is a door in Saltmere; build(id)
# makes the map definition for the room behind it. The room is the building's own footprint in
# tiles, so inside and outside agree. The look is the inn's (copied, not shared: the inn entry
# in maps.gd does not change). Every door is on the south face; the portal is the step one tile
# south of the door, and leaving puts the hero one tile south of the step (or at "out").
#
# LIST fields: kind, name, x0 y0 x1 y1 (footprint, inclusive), door, step (Saltmere tiles),
# optional "out" (where the hero stands after leaving, when step + (0, 1) is not walkable),
# optional "door_x": the interior's door column when it isn't door x - x0 (T89 moved the L-shaped
# townhouses' doors one tile left, not their interiors).

const TOWN := Vector2i(88, 176)      # where the town stands in the province (the same as Maps.TOWN)

const LIST := {
	"cottage_west": {"kind": "cottage", "name": "Netmender's Cottage", "x0": 8 + TOWN.x, "y0": 59 + TOWN.y, "x1": 13 + TOWN.x, "y1": 65 + TOWN.y,
		"door": Vector2i(10, 65) + TOWN, "step": Vector2i(10, 66) + TOWN},
	"cottage_east": {"kind": "cottage", "name": "Saltcooper's Cottage", "x0": 40 + TOWN.x, "y0": 57 + TOWN.y, "x1": 45 + TOWN.x, "y1": 63 + TOWN.y,
		"door": Vector2i(42, 63) + TOWN, "step": Vector2i(42, 64) + TOWN},
	# the rampart runs along the tile south of the farmhouse step: leave to the west of it
	"farmhouse": {"kind": "cottage", "name": "Hollowfield Farmhouse", "x0": 33 + TOWN.x, "y0": 36 + TOWN.y, "x1": 38 + TOWN.x, "y1": 41 + TOWN.y,
		"door": Vector2i(35, 41) + TOWN, "step": Vector2i(35, 42) + TOWN, "out": Vector2i(34, 42) + TOWN},
	"townhouse_north": {"kind": "townhouse", "name": "Chandler's Townhouse", "x0": 11 + TOWN.x, "y0": 44 + TOWN.y, "x1": 17 + TOWN.x, "y1": 51 + TOWN.y,
		"door": Vector2i(13, 51) + TOWN, "step": Vector2i(13, 52) + TOWN, "door_x": 3},
	"townhouse_south": {"kind": "townhouse", "name": "Ropewalker's Townhouse", "x0": 48 + TOWN.x, "y0": 44 + TOWN.y, "x1": 54 + TOWN.x, "y1": 51 + TOWN.y,
		"door": Vector2i(50, 51) + TOWN, "step": Vector2i(50, 52) + TOWN, "door_x": 3},
	"warehouse_north": {"kind": "warehouse", "name": "Harbour Warehouse", "x0": 35 + TOWN.x, "y0": 68 + TOWN.y, "x1": 44 + TOWN.x, "y1": 75 + TOWN.y,
		"door": Vector2i(39, 75) + TOWN, "step": Vector2i(39, 76) + TOWN},
	"warehouse_south": {"kind": "warehouse", "name": "Tallow Store", "x0": 52 + TOWN.x, "y0": 57 + TOWN.y, "x1": 55 + TOWN.x, "y1": 64 + TOWN.y,
		"door": Vector2i(53, 64) + TOWN, "step": Vector2i(53, 65) + TOWN},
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


static func build(id: String) -> Dictionary:
	var e: Dictionary = LIST[id]
	var w: int = e["x1"] - e["x0"] + 1
	var d: int = e["y1"] - e["y0"] + 1
	var door_x: int = e.get("door_x", (e["door"] as Vector2i).x - int(e["x0"]))
	var rows := interior_rows(w, d, door_x, e["kind"])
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
			"P": {"top": "stone_top", "side": "plaster_side", "h": 125},
			"e": {"top": "stone_top", "side": "plaster_side", "h": 16},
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
	def.merge(glow(e["kind"], w, d, door_x + 1), true)
	return def
