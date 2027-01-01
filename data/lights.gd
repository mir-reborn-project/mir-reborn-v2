extends RefCounted
# What he sees by in the dark (T211). "reach" is in the lighting pass's px (a tile is 68), "burn" in seconds.

const TODAY := {"reach": 360.0, "strength": 1.0, "colour": Color(1.0, 0.88, 0.7)}   # a lit candle, and where the lamps do it
const NONE := {"reach": 170.0, "strength": 0.6, "colour": Color(1.0, 0.88, 0.7)}    # himself and the next tile
const PALE := Color(0.82, 0.96, 0.92)                                               # the crystals' sea-green, made paler

const KINDS := {
	"candle": {"name": "candle", "item": "light_candle", "burn": 330.0, "reach": 360.0, "strength": 1.0, "colour": Color(1.0, 0.88, 0.7)},
	"glim": {"name": "Salt Glim", "item": "light_glim", "burn": 1800.0, "reach": 380.0, "strength": 1.0, "colour": PALE},
	"deep": {"name": "Deep Glim", "item": "light_deep", "burn": 7200.0, "reach": 420.0, "strength": 1.05, "colour": PALE},
}
const ORDER := ["candle", "glim", "deep"]          # cheapest first
const MAX := {"candle": 20, "glim": 5, "deep": 5}  # the belt
const START := {"candle": 5, "glim": 0, "deep": 0}  # a new hero, and an old save
const ARMOUR := "deep"                             # armour with "light": true gives this, for ever (T215)
const MATE := {"reach": 160.0, "strength": 0.5, "colour": Color(1.0, 0.88, 0.7)}    # the party's candle ends: free

const GUTTER := 20.0       # s: its last, flickering
const GUTTER_REACH := 0.7
const EASE := 0.6          # s: a change is eased, never a jump
const LAMP_ZONES := 2      # Saltmere's first "ambience_zones": the walled town and the island
