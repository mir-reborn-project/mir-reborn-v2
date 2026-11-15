extends RefCounted
class_name DayNight
# Day and night for maps with "day_night": true (Saltmere). Not saved.
# time: 0 = midnight, 0.5 = noon. main.gd calls advance() every frame.

const DAY_SECONDS := 600.0
const START_TIME := 0.3
const NIGHT := Color(0.34, 0.36, 0.5)       # moonlit but readable
const TWILIGHT := Color(0.78, 0.6, 0.5)     # warm grey-orange
const DAY := Color(1, 1, 1)
# Keyframes: [time, colour]. Day is white from 0.27 to 0.73.
const KEYS := [
	[0.0, NIGHT], [0.18, NIGHT], [0.22, TWILIGHT], [0.27, DAY],
	[0.73, DAY], [0.78, TWILIGHT], [0.82, NIGHT], [1.0, NIGHT],
]

var time := START_TIME
var paused := false   # tests pin the time


func advance(delta: float) -> void:
	if not paused:
		time = fposmod(time + delta / DAY_SECONDS, 1.0)


func ambient() -> Color:
	for i in range(1, KEYS.size()):
		var a: Array = KEYS[i - 1]
		var b: Array = KEYS[i]
		if time <= b[0]:
			var k: float = (time - a[0]) / maxf(0.0001, b[0] - a[0])
			return (a[1] as Color).lerp(b[1], k)
	return NIGHT


# 1 by day, 0 at night: the fraction of the way from night to day white.
func shadow_strength() -> float:
	var a := ambient()
	return clampf((a.r - NIGHT.r) / (1.0 - NIGHT.r), 0.0, 1.0)


func lamps_on() -> bool:
	var a := ambient()
	return a.r < 0.99 or a.g < 0.99 or a.b < 0.99
