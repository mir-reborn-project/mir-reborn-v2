extends RefCounted
# Ability state: cooldown timers and Iron Skin. Not saved. use() only decides what
# to hit; main.gd applies the damage.

const Data := preload("res://data/talents.gd")

var talents
var cd := {}          # id -> seconds left
var skin_t := 0.0     # Iron Skin seconds left


func _init(t) -> void:
	talents = t


func tick(delta: float) -> void:
	for id in cd.keys():
		cd[id] = maxf(0.0, float(cd[id]) - delta)
	skin_t = maxf(0.0, skin_t - delta)


func left(id: String) -> float:
	return float(cd.get(id, 0.0))


func mana_cost(id: String) -> int:
	return int(Data.find(id).get("mana", 0))


func can_use(id: String) -> bool:
	return talents.has(id) and left(id) <= 0.0


func skin_active() -> bool:
	return skin_t > 0.0


func clear() -> void:
	cd.clear()
	skin_t = 0.0


func cooldown_of(id: String) -> float:
	match id:
		"cleave":
			return float(Data.find("reaper" if talents.reaper() else "cleave")["cooldown"])
		"firebolt":
			return talents.firebolt_cooldown()
	return float(Data.find(id)["cooldown"])


static func _dist(a, b) -> int:
	return maxi(absi(int(a.x) - int(b.x)), absi(int(a.y) - int(b.y)))


# Returns [] when it cannot be used or has nothing to hit (no cooldown is spent then).
# Otherwise [{"m": monster or null, "mult": float, "kind": id}] (Iron Skin: one entry, m null).
func use(id: String, player: Vector2i, monsters: Array, target) -> Array:
	if not can_use(id):
		return []
	var hits := []
	match id:
		"cleave":
			var mult := float(Data.find("reaper" if talents.reaper() else "cleave")["mult"])
			var r := int(Data.find("cleave")["range"])
			for m: Dictionary in monsters:
				if m["alive"] and _dist(m["pos"], player) <= r:
					hits.append({"m": m, "mult": mult, "kind": id})
		"firebolt":
			var tgt = null
			var rng := int(Data.find("firebolt")["range"])
			if target != null and target["alive"] and _dist(target["pos"], player) <= rng:
				tgt = target
			else:
				var best := 999
				for m: Dictionary in monsters:
					var d := _dist(m["pos"], player)
					if m["alive"] and d <= rng and d < best:
						best = d
						tgt = m
			if tgt != null:
				var mult: float = talents.firebolt_mult()
				hits.append({"m": tgt, "mult": mult, "kind": id})
				if talents.wildfire():
					var sp := float(Data.find("wildfire")["splash"])
					for m: Dictionary in monsters:
						if m != tgt and m["alive"] and _dist(m["pos"], tgt["pos"]) <= 1:
							hits.append({"m": m, "mult": mult * sp, "kind": id})
		"iron_skin":
			skin_t = float(Data.find("iron_skin")["duration"])
			hits.append({"m": null, "mult": 0.0, "kind": id})
	if not hits.is_empty():
		cd[id] = cooldown_of(id)
	return hits
