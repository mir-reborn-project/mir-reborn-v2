# Building interiors: one shared template (T27). Each LIST entry is a door in Saltmere; build(id)
# makes the map definition for the room behind it. The room is the building's own footprint in
# tiles, so inside and outside agree. The look is the inn's (copied, not shared: the inn entry
# in maps.gd does not change). Every door is on the south face; the portal is the step one tile
# south of the door, and leaving puts the hero one tile south of the step (or at "out").
#
# LIST fields: kind, name, x0 y0 x1 y1 (footprint, inclusive), door, step (Saltmere tiles),
# optional "out" (where the hero stands after leaving, when step + (0, 1) is not walkable).

const LIST := {
	"cottage_west": {"kind": "cottage", "name": "Netmender's Cottage", "x0": 8, "y0": 58, "x1": 13, "y1": 64,
		"door": Vector2i(10, 64), "step": Vector2i(10, 65)},
	"cottage_east": {"kind": "cottage", "name": "Saltcooper's Cottage", "x0": 43, "y0": 58, "x1": 48, "y1": 64,
		"door": Vector2i(45, 64), "step": Vector2i(45, 65)},
	# the town wall runs along the tile south of the farmhouse step: leave to the west of it
	"farmhouse": {"kind": "cottage", "name": "Hollowfield Farmhouse", "x0": 33, "y0": 36, "x1": 38, "y1": 41,
		"door": Vector2i(35, 41), "step": Vector2i(35, 42), "out": Vector2i(34, 42)},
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
	var rows: Array = []
	for r: Array in grid:
		rows.append("".join(r))
	return rows


# What the furniture adds besides blocks: the rug, the fire and the lights.
static func glow(kind: String, w: int, d: int) -> Dictionary:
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


static func build(id: String) -> Dictionary:
	var e: Dictionary = LIST[id]
	var w: int = e["x1"] - e["x0"] + 1
	var d: int = e["y1"] - e["y0"] + 1
	var rows := interior_rows(w, d, (e["door"] as Vector2i).x - int(e["x0"]), e["kind"])
	var def := {
		"name": e["name"],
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
	def.merge(glow(e["kind"], w, d), true)
	return def
