extends RefCounted
# Ability state: cooldown timers and Iron Skin. Not saved. use() only decides what
# to hit; main.gd applies the damage.

const Data := preload("res://data/talents.gd")
const SkillData := preload("res://data/skills.gd")   # T121: the abilities' rows

var talents
var free_tile := Callable()   # main.tile_free, for Cinder Step (T122)
var step_to := Vector2i.ZERO   # the tile Cinder Step chose
var cd := {}          # id -> seconds left
var skin_t := 0.0     # Iron Skin seconds left
var ward_t := 0.0     # Ash Ward seconds left
var mend_t := 0.0     # Brine Mend seconds left (T50)
var ashen_t := 0.0    # Ashen Hide's wait (T121)
var rekindle_t := 0.0 # Rekindle's wait (T123)
var strikes := 0      # Strikes landed, for Heavy Hand's every 4th (T121)
var power := 0        # kill-power stacks (T46)
var power_idle := 0.0 # seconds since the last kill / last stack lost
const POWER_HOLD := 8.0
const POWER_FADE := 2.0
const POWER_STEP := 0.1   # damage per stack


func _init(t) -> void:
	talents = t


func tick(delta: float) -> void:
	for id in cd.keys():
		cd[id] = maxf(0.0, float(cd[id]) - delta)
	skin_t = maxf(0.0, skin_t - delta)
	ward_t = maxf(0.0, ward_t - delta)
	mend_t = maxf(0.0, mend_t - delta)
	ashen_t = maxf(0.0, ashen_t - delta)
	rekindle_t = maxf(0.0, rekindle_t - delta)
	if power > 0:
		power_idle += delta
		if power_idle >= POWER_HOLD:
			power -= 1
			power_idle = POWER_HOLD - POWER_FADE


func add_power(max_stacks: int) -> void:
	power = mini(max_stacks, power + 1)
	power_idle = 0.0


# Damage / duration / heal factor for the marked ability: +10% a stack, x2 when empowered.
func power_factor(stacks: int, empowered: bool) -> float:
	return 2.0 if empowered else 1.0 + POWER_STEP * stacks


func left(id: String) -> float:
	return float(cd.get(id, 0.0))


func mana_cost(id: String) -> int:
	return int(_row(id).get("mana", 0))


func can_use(id: String) -> bool:
	return talents.has(id) and left(id) <= 0.0


func skin_active() -> bool:
	return skin_t > 0.0


func ward_active() -> bool:
	return ward_t > 0.0


func mend_active() -> bool:
	return mend_t > 0.0


func clear() -> void:
	cd.clear()
	skin_t = 0.0
	ward_t = 0.0
	mend_t = 0.0
	ashen_t = 0.0
	rekindle_t = 0.0
	strikes = 0
	power = 0
	power_idle = 0.0


func cooldown_of(id: String) -> float:
	match id:
		"cleave":
			return talents.cleave_cooldown()
		"firebolt":
			return talents.firebolt_cooldown()
		"salt_charm":
			return talents.charm_cooldown()
		"brine_mend":
			return talents.mend_cooldown()
		"cinder_step":   # Cinder Veil
			return float(_row(id)["cooldown"]) - (float(Data.find("cinder_veil")["cooldown"]) if talents.cinder_veil() else 0.0)
	return float(_row(id)["cooldown"])


# An ability's row (data/skills.gd) or a talent's (data/talents.gd).
static func _row(id: String) -> Dictionary:
	var r: Dictionary = SkillData.find(id)
	return r if not r.is_empty() else Data.find(id)


static func _dist(a, b) -> int:
	return maxi(absi(int(a.x) - int(b.x)), absi(int(a.y) - int(b.y)))


# Returns [] when it cannot be used or has nothing to hit (no cooldown is spent then).
# Otherwise [{"m": monster or null, "mult": float, "kind": id}] (Iron Skin: one entry, m null).
func use(id: String, player: Vector2i, monsters: Array, target) -> Array:
	if not can_use(id):
		return []
	var hits := []
	match id:
		"cleave":   # T123: the three in front (EFFECTS.md); Wide Arc every foe within 1, Reaper within 2
			var mult: float = talents.cleave_mult()
			if talents.cleave_all():
				var r: int = talents.cleave_range()
				for m: Dictionary in monsters:
					if m["alive"] and _dist(m["pos"], player) <= r:
						hits.append({"m": m, "mult": mult, "kind": id})
			else:
				var tgt = _pick(target, player, monsters, 1)
				if tgt != null:
					var front := front_tiles(player, tgt["pos"])
					for m: Dictionary in monsters:
						if m["alive"] and m["pos"] in front:
							hits.append({"m": m, "mult": mult, "kind": id})
		"firebolt":
			var tgt = null
			var rng := int(_row("firebolt")["range"])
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
				hits.append({"m": tgt, "mult": mult, "kind": id, "main": true})
				if talents.wildfire():
					var sp := float(_row("wildfire")["splash"])
					for m: Dictionary in monsters:
						if m != tgt and m["alive"] and _dist(m["pos"], tgt["pos"]) <= 1:
							hits.append({"m": m, "mult": mult * sp, "kind": id})
				if talents.leaping_flame():   # T123: on to the two nearest other foes within 3 of the target
					var lf := _row("leaping_flame")
					for m in _nearest(tgt, monsters, hits, int(lf["range"]), int(lf["count"])):
						hits.append({"m": m, "mult": mult * float(lf["mult"]), "kind": id, "leap": true})
		"salt_charm":
			var tgt = null
			var rng := int(_row("salt_charm")["range"])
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
				hits.append({"m": tgt, "mult": talents.charm_mult(), "kind": id, "main": true})
				if talents.salt_shards():   # T123: three foes beside the target take 60%
					var ss := _row("salt_shards")
					for m in _nearest(tgt, monsters, hits, 1, int(ss["count"])):
						hits.append({"m": m, "mult": talents.charm_mult() * float(ss["mult"]), "kind": id})
		"brine_mend":
			mend_t = talents.mend_time()
			hits.append({"m": null, "mult": 0.0, "kind": id})
		"flashfire":
			var fr: int = talents.flash_range()
			for m: Dictionary in monsters:
				if m["alive"] and _dist(m["pos"], player) <= fr:
					hits.append({"m": m, "mult": talents.flash_mult(), "kind": id})
		"ash_ward":
			ward_t = float(_row("ash_ward")["duration"])
			hits.append({"m": null, "mult": 0.0, "kind": id})
		"shoulder_rush":
			var tgt = null
			var rng: int = talents.rush_range()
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
				var mult: float = talents.rush_mult()
				hits.append({"m": tgt, "mult": mult, "kind": id})
				if talents.battering_ram():
					for m: Dictionary in monsters:
						if m != tgt and m["alive"] and _dist(m["pos"], tgt["pos"]) <= 1:
							hits.append({"m": m, "mult": mult, "kind": id})
		"sunder":
			var tgt = null
			var best := 999
			var sr := int(_row("sunder")["range"])
			if target != null and target["alive"] and _dist(target["pos"], player) <= sr:
				tgt = target
			else:
				for m: Dictionary in monsters:
					var d := _dist(m["pos"], player)
					if m["alive"] and d <= sr and d < best:
						best = d
						tgt = m
			if tgt != null:
				var sd := _row("sunder")
				var mult := float(sd["mult"])
				if float(tgt["hp"]) < talents.sunder_low() * float(tgt["maxhp"]):
					mult *= float(sd["low_mult"])
				hits.append({"m": tgt, "mult": mult, "kind": id})
		"cinder_step":
			var to := cinder_tile(player, monsters)
			if to != player:
				step_to = to
				hits.append({"m": null, "mult": 0.0, "kind": id, "to": to})
		"bitter_mark":
			var tgt = null
			var best := 999
			var br := int(_row("bitter_mark")["range"])
			if target != null and target["alive"] and _dist(target["pos"], player) <= br:
				tgt = target
			else:
				for m: Dictionary in monsters:
					var d := _dist(m["pos"], player)
					if m["alive"] and d <= br and d < best:
						best = d
						tgt = m
			if tgt != null:
				hits.append({"m": tgt, "mult": 0.0, "kind": id})
		"bind_drowned":
			hits.append({"m": null, "mult": 0.0, "kind": id})
		"iron_skin":
			skin_t = talents.skin_time()
			hits.append({"m": null, "mult": 0.0, "kind": id})
	if not hits.is_empty():
		cd[id] = cooldown_of(id)
	return hits


# The target if alive and within r, else the nearest live foe within r (null if none).
static func _pick(target, player: Vector2i, monsters: Array, r: int):
	if target != null and target["alive"] and _dist(target["pos"], player) <= r:
		return target
	var tgt = null
	var best := 999
	for m: Dictionary in monsters:
		var d := _dist(m["pos"], player)
		if m["alive"] and d <= r and d < best:
			best = d
			tgt = m
	return tgt


# Cleave's three in front (T123, EFFECTS.md): the tile toward the foe and the two beside it on the ring.
const RING := [Vector2i(0, -1), Vector2i(1, -1), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 0), Vector2i(-1, -1)]
static func front_tiles(player: Vector2i, toward: Vector2i) -> Array:
	var d := Vector2i(signi(toward.x - player.x), signi(toward.y - player.y))
	var i := RING.find(d)
	if i < 0:
		return []
	return [player + RING[(i + 7) % 8], player + RING[i], player + RING[(i + 1) % 8]]


# The `count` nearest live foes within r of `of`, not `of` and not already hit.
static func _nearest(of: Dictionary, monsters: Array, hits: Array, r: int, count: int) -> Array:
	var hit := hits.map(func(h): return h["m"])
	var near := monsters.filter(func(m): return m["alive"] and m != of and not m in hit and _dist(m["pos"], of["pos"]) <= r)
	near.sort_custom(func(a, b): return _dist(a["pos"], of["pos"]) < _dist(b["pos"], of["pos"]))
	return near.slice(0, count)


# Cinder Step (T122): the free tile within its reach that lies farthest from the nearest foe (ties: the nearer
# step). `player` itself when no foe is within 8 tiles or no tile does better than where he stands.
func cinder_tile(player: Vector2i, monsters: Array) -> Vector2i:
	var foes := []
	for m: Dictionary in monsters:
		if m["alive"] and _dist(m["pos"], player) <= 8:
			foes.append(m["pos"])
	if foes.is_empty() or not free_tile.is_valid():
		return player
	var reach: int = talents.skills.step_reach() if talents.skills != null else int(_row("cinder_step")["reach"])   # by rank (T181)
	var best := player
	var best_d := _near(player, foes)
	for dy in range(-reach, reach + 1):
		for dx in range(-reach, reach + 1):
			var t := player + Vector2i(dx, dy)
			if t == player or not free_tile.call(t):
				continue
			var d := _near(t, foes)
			if d > best_d or (d == best_d and best != player and _dist(t, player) < _dist(best, player)):
				best = t
				best_d = d
	return best


static func _near(t: Vector2i, foes: Array) -> int:
	var d := 999
	for f in foes:
		d = mini(d, _dist(t, f))
	return d
