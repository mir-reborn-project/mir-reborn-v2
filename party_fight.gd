extends RefCounted
# What the party does in a fight (T202, plan/cards/T202.md; made in party.gd as `fight`): the short path beside main.use_ability. The Sellswords
# rush their foe, stand in front, cleave, Sunder and wear Iron Skin when pressed, and the first shouts the foes near onto himself; the Ashcaller keeps
# 4 to 6 tiles off, throws Firebolt (it burns those beside its target too), walks in where three foes stand close for Flashfire, leaves by Cinder Step and
# wears Ash Ward; the Saltbinder keeps off too, throws Salt Charm, marks a strong foe, raises the Drowned Captain and a small crew (crew.gd `whose`)
# and mends whoever is worst hurt, the hero first. All of them leave the tiles a boss has marked, a little late, now and then too late. And they speak, seldom.
# Who does what, how often and how far: data/party.gd (DOES, WAIT, OFF, SHOUT, MEND, BURN, GUARD, WARD, CREW, SEES); the words: data/chatter.gd PARTY.
# Each has an abilities.gd of their own (`m["does"]`): it says whom an ability hits and keeps the waits. What it does to a foe is here: a
# roll of their own Strike times its number, landing when its effect arrives (fx.arrivals), and nothing of the hero's.

const Data := preload("res://data/party.gd")
const Chatter := preload("res://data/chatter.gd")
const SkillData := preload("res://data/skills.gd")
const Abilities := preload("res://abilities.gd")
const Talents := preload("res://talents.gd")
const MINDS := 0.1          # s between two thoughts about what to do next, for one who found nothing to do
const BACK := 2.2           # s from one step back to the next: between them he stands his ground
const BACK_STEPS := 3       # tiles such a step back is, at the most
const TETHER := 6           # tiles from the hero that they never step back past
const ROUND := 2            # steps more than the straight way at which there is a wall between him and his foe
const GIVES := 0.8          # how far a foe gives to an ability of theirs, of a blow of the hero's: he flinches too
const START := 0.45         # and how far he starts at the shout
const SOFT := -8.0          # dB: their casts, under his
const RUSH_TIME := 0.15     # s a rush takes, and Cinder Step's (the hero's own: main.rush_to, step_to)
const LOOKS := 0.5          # s between two looks for a place to burn from
const TRIES := 6            # of the best tiles, how many are looked at for a way there

# What an ability of theirs asks of talents.gd: every lesson known, no talent bought but TALENTS'.
class Taught:
	func knows(_id: String) -> bool:
		return true

var game
var plain = Talents.new()
var own := {}               # id -> a talents.gd of their own, for whoever has one (Data.TALENTS)
var blows: Array = []       # on their way: {"t": s left, "m": the foe, "from": where he stood, "dmg", "id"}
var mends: Array = []       # {"who": the NPC or null (the hero), "left": health still to come, "rate": a second, "acc"}
var quiet_t := 0.0          # s until one of them speaks again
var kept: Array = []        # a line that waits for that: [row, line, s it is still worth saying]
var clock := 0.0
var awake: Array = []       # the foes awake, as of awake_at
var awake_at := -1.0
var used := {}              # times each ability was used (the tests)


func _init(g) -> void:
	game = g
	plain.skills = Taught.new()
	for id: String in Data.TALENTS:
		own[id] = Talents.new()
		own[id].skills = plain.skills
		own[id].ranks = (Data.TALENTS[id] as Dictionary).duplicate()


# What one of them has learned (fx.gd asks it too).
func learned(n: Dictionary):
	return own.get(n.get("mate", ""), plain)


# One comes along (party.gd): what he can do, not all of it in the first breath.
func teach(m: Dictionary) -> void:
	m["does"] = Abilities.new(own.get(m["id"], plain))
	for id: String in Data.DOES[m["id"]]:
		m["does"].cd[id] = randf_range(0.2, 1.5)


# The floor goes (party.leave). What the hero is being mended of goes with him.
func clear() -> void:
	for m: Dictionary in game.party.here:
		if game.crew.whose == m["id"]:      # her crew stay behind: she may raise them again down there
			m["does"].cd["bind_drowned"] = minf(m["does"].left("bind_drowned"), 2.0)
	blows.clear()
	mends = mends.filter(func(d: Dictionary) -> bool: return d["who"] == null)
	kept.clear()
	awake.clear()
	awake_at = -1.0


func tick(delta: float) -> void:
	clock += delta
	for m: Dictionary in game.party.here:
		m["does"].tick(delta)
	for i in range(blows.size() - 1, -1, -1):
		var b: Dictionary = blows[i]
		b["t"] -= delta
		if b["t"] <= 0.0:
			blows.remove_at(i)
			_land(b)
	for i in range(mends.size() - 1, -1, -1):
		if _mend_on(mends[i], delta):
			mends.remove_at(i)
	quiet_t -= delta
	if not kept.is_empty():
		kept[2] -= delta
		if kept[2] <= 0.0 or kept[0]["npc"] == null:
			kept.clear()
		elif quiet_t <= 0.0:
			var l := kept
			kept = []
			speak(l[0], l[1])


# The foes awake that one may strike.
func foes() -> Array:
	if awake_at != clock:
		awake_at = clock
		awake = game.monsters.filter(func(m: Dictionary) -> bool: return m["engaged"] and game.party.fair(m))
	return awake


# ---------------------------------------------------------------- what one does now (npcs.gd update_thrall)

func far_off(n: Dictionary) -> bool:
	var m = game.party.of(n)
	return m != null and Data.OFF.has(m["class"])


# One who stands on his tile with no blow under way: "Cast" or "Attack" (that clip, an ability has begun), "go" (he has something better
# to do than strike or follow: a path is laid, or he waits), or "" (update_thrall's Strike and walk).
func act(n: Dictionary, foe) -> String:
	var m = game.party.of(n)
	if m == null:
		return ""
	if n["shot_t"] <= 0.0 and "cinder_step" in Data.DOES[m["id"]] and on_seen_mark(n):      # out of a boss's mark in one step
		var out := _try(n, m, ["cinder_step"], foe)
		if out != "":
			return out
	if _clears_out(n):
		return "go"
	var burns: bool = n.get("in", false)      # on his way in among them, for Flashfire
	if burns:
		var path: Array = n["path"]
		var at: Vector2i = path[path.size() - 1] if not path.is_empty() else n["pos"]
		if (not path.is_empty() or n["shot_t"] > 0.0) and within(at, plain.flash_range()) >= int(Data.BURN["foes"]) and not n.get("runs", false) and on_him(n) == 0:
			return "go"
		path.clear()
		n["in"] = false
		n["mind_t"] = 0.0
	if n.get("backs", false):
		if not (n["path"] as Array).is_empty():
			return "go"
		n["backs"] = false
	var off: bool = Data.OFF.has(m["class"])
	if off and foe != null and not (n["path"] as Array).is_empty() and game.cheb(foe["pos"] - n["pos"]) < int(Data.OFF[m["class"]][1]) and sees(n, foe):
		(n["path"] as Array).clear()      # near enough
	var strikes: bool = foe != null and n["shot_t"] <= 0.0 and game.cheb(foe["pos"] - n["pos"]) <= 1      # (an ability before the next plain blow)
	if (strikes or float(n.get("mind_t", 0.0)) <= clock) and not n.get("runs", false):
		var ready: bool = n["shot_t"] <= 0.0
		if off and ready:
			var first := _try(n, m, Data.AT_ONCE, foe)
			if first != "":
				return first
		if off and not burns and _step_back(n, 1):      # away from whoever is on him, before anything else
			return "go"
		if ready:
			var clip := _try(n, m, Data.DOES[m["id"]], foe)
			if clip != "":
				return clip
			if _goes_in(n, m):
				return "go"
		if off and _step_back(n, int(Data.OFF[m["class"]][0]) - 1):
			return "go"
		n["mind_t"] = clock + MINDS
	if off and foe != null and (n["path"] as Array).is_empty():
		_face(n, foe["pos"])
	return ""


# The first of `ids` that is his, whose turn has come and that has a use: its clip, begun; "" if none.
func _try(n: Dictionary, m: Dictionary, ids: Array, foe) -> String:
	for id: String in ids:
		if id in Data.DOES[m["id"]] and m["does"].left(id) <= 0.0:
			var clip := _use(n, m, id, foe)
			if clip != "":
				used[id] = int(used.get(id, 0)) + 1
				m["does"].cd[id] = float(Data.WAIT[id])
				return clip
	return ""


# Foes awake within `r` tiles of `t`.
func within(t: Vector2i, r: int) -> int:
	var k := 0
	for f: Dictionary in foes():
		k += 1 if game.cheb(f["pos"] - t) <= r else 0
	return k


# Foes that go for him.
func on_him(n: Dictionary) -> int:
	return foes().filter(func(f: Dictionary) -> bool: return is_same(f.get("aim"), n)).size()


func _share(n: Dictionary) -> float:
	return float(n["hp"]) / maxf(1.0, float(n["hp_max"]))


# What he takes of a blow (crew.hurt): half behind Iron Skin or Ash Ward.
func taken(n: Dictionary, dmg: int) -> int:
	var m = game.party.of(n)
	if m == null:
		return dmg
	var part := 1.0
	if m["does"].skin_active():
		part = float(SkillData.find("iron_skin")["taken"])
	elif m["does"].ward_active():
		part = float(Data.WARD["taken"])
	return maxi(1, roundi(dmg * part)) if part < 1.0 else dmg


# How near one goes to his foe: beside it, or as far off as his spells reach, once nothing stands between.
func keep(n: Dictionary, foe: Dictionary) -> int:
	return int(Data.OFF[game.party.of(n)["class"]][1]) - 1 if far_off(n) and sees(n, foe) else 1


# No wall between them: the way there is about as long as the line.
func sees(n: Dictionary, foe: Dictionary) -> bool:
	var known: Array = n.get("sees", [])
	if known.is_empty() or known[0] != n["pos"] or known[1] != foe["pos"]:
		known = [n["pos"], foe["pos"], open(n["pos"], foe["pos"])]
		n["sees"] = known
	return known[2]


func open(from: Vector2i, to: Vector2i) -> bool:
	var way: Array[Vector2i] = game.astar.get_id_path(from, to, true)
	return way.size() > 0 and way[way.size() - 1] == to and way.size() - 1 <= game.cheb(to - from) + ROUND


func _face(n: Dictionary, at: Vector2i) -> void:
	var d: Vector2i = at - n["pos"]
	if d != Vector2i.ZERO:
		n["face"] = game.dir_name(Vector2i(signi(d.x), signi(d.y)))


# ---------------------------------------------------------------- the abilities

# The clip of ability `id` if it has a use now, and has begun; else "".
func _use(n: Dictionary, m: Dictionary, id: String, foe) -> String:
	match id:
		"shout":
			var near := foes().filter(func(f: Dictionary) -> bool: return game.cheb(f["pos"] - n["pos"]) <= int(Data.SHOUT["range"]))
			if not near.any(func(f: Dictionary) -> bool: return not is_same(f.get("aim"), n)):      # (all on him already)
				return ""
			_begin(n, "Cast", null)
			game.crew.shout(n, near, float(Data.SHOUT["time"]))
			game.fx.shout(n, int(Data.SHOUT["range"]))
			for f: Dictionary in near:      # each starts as it reaches him
				blows.append({"t": 0.06 + game.fx.SHOUT_PACE * game.cheb(f["pos"] - n["pos"]), "m": f, "from": n["draw"], "dmg": 0, "id": id})
			return "Cast"
		"mend":
			var hurt := worst(n)
			if hurt.is_empty():
				return ""
			_begin(n, "Cast", hurt[0]["pos"] if hurt[0] != null else game.player)
			_mend(n, hurt[0])
			return "Cast"
		"iron_skin":
			var many := on_him(n)
			if many < int(Data.GUARD["foes"]) and (many == 0 or _share(n) >= float(Data.GUARD["under"])):
				return ""
			m["does"].skin_t = float(SkillData.find(id)["duration"])
			_begin(n, "Cast", null)
			game.fx.guard(n, "iron", m["does"].skin_t)
			return "Cast"
		"ash_ward":
			if not (on_him(n) > 0 and within(n["pos"], 3) > 0 or within(n["pos"], 6) >= int(Data.WARD["foes"]) or _share(n) < float(Data.WARD["under"]) and within(n["pos"], 6) > 0):
				return ""
			m["does"].ward_t = float(SkillData.find(id)["duration"])
			_begin(n, "Cast", null)
			game.fx.guard(n, "ash", m["does"].ward_t)
			return "Cast"
		"bind_drowned":
			if foe == null or game.crew.captain() != null or not (foe["boss"] or foe["elite"] or foes().size() >= int(Data.CREW["foes"])):
				return ""
			_begin(n, "Cast", foe["pos"])
			game.crew.call_for(n)
			speak(m, _one_of("calls"))
			return "Cast"
		"shoulder_rush":
			return _rush(n, m, foe)
		"cinder_step":
			return _cinder_step(n)
		"sunder", "bitter_mark":      # not wasted on one about to fall; Sunder's double is for one nearly dead
			if foe == null or float(foe.get("mark_t", 0.0)) > 0.0 and id == "bitter_mark":
				return ""
			var nearly: bool = id == "sunder" and float(foe["hp"]) < plain.sunder_low() * float(foe["maxhp"])
			if not nearly and float(foe["hp"]) < float(Data.WORTH[id]) * game.party.blow(n):
				return ""
	var from: Array = foes()
	if id in ["firebolt", "salt_charm", "bitter_mark", "sunder"]:      # at his own foe, and through no wall
		if foe == null or game.cheb(foe["pos"] - n["pos"]) > int(SkillData.find(id)["range"]) or not sees(n, foe):
			return ""
	elif id == "flashfire" and from.filter(func(f: Dictionary) -> bool: return game.cheb(f["pos"] - n["pos"]) <= plain.flash_range()).size() < Data.CROWD:
		return ""
	var hits: Array = m["does"].use(id, n["pos"], from, foe)
	if hits.is_empty():
		return ""
	var clip: String = SkillData.find(id).get("clip", "Cast")
	_begin(n, clip, foe["pos"] if foe != null else hits[0]["m"]["pos"])
	game.fx.cast_by(n, id, hits)
	if m["class"] == "saltbinder":      # her sailors leap at whom she casts at, as the hero's do
		game.crew.leap_at(hits[0]["m"], m["id"])
	if id == "bitter_mark":
		_mark(n, hits[0]["m"])
		return clip
	for h: Dictionary in hits:
		blows.append({"t": float(h.get("at", 0.0)), "m": h["m"], "from": n["draw"], "dmg": maxi(1, roundi(game.party.blow(n) * float(h["mult"]))), "id": id})
	return clip


# Shoulder Rush: at a foe 2 to 4 tiles off he is beside it at once, and it stands stunned, if it is no boss (_land).
func _rush(n: Dictionary, m: Dictionary, foe) -> String:
	if foe == null or game.cheb(foe["pos"] - n["pos"]) < 2 or game.cheb(foe["pos"] - n["pos"]) > plain.rush_range() or not sees(n, foe):
		return ""
	var to: Vector2i = game.crew._beside(foe["pos"], n["pos"])
	if to == n["pos"] or marked(to) or not open(n["pos"], to):
		return ""
	var hits: Array = m["does"].use("shoulder_rush", n["pos"], [foe], foe)
	if hits.is_empty():
		return ""
	_begin(n, "Attack", foe["pos"])
	game.fx.cast_by(n, "shoulder_rush", hits)
	blows.append({"t": float(hits[0].get("at", 0.0)), "m": foe, "from": n["draw"], "dmg": maxi(1, roundi(game.party.blow(n) * float(hits[0]["mult"]))), "id": "shoulder_rush"})
	_slide(n, to)
	_face(n, foe["pos"])
	return "Attack"


# Cinder Step: with a foe beside him (while the hero stands), or on a boss's mark, he is gone to the tile best away from them that he could have walked to, never far from
# the hero; the floor he left smoulders with his own fire.
func _cinder_step(n: Dictionary) -> String:
	if (game.hero_dead or within(n["pos"], 1) == 0) and not on_seen_mark(n):
		return ""
	var to := _far_tile(n)
	if to == n["pos"]:
		return ""
	var row: Dictionary = SkillData.find("cinder_step")
	_begin(n, "Cast", null)
	game.fx.cast_by(n, "cinder_step", [{"m": null, "to": to}])
	game.smoulders.append({"tile": n["pos"], "t": float(row["smoulder"]), "acc": 0.0, "dot": float(row["dot"]), "hit": float(game.party.blow(n))})
	_slide(n, to)
	n["backs"] = false
	return "Cast"


func _slide(n: Dictionary, to: Vector2i) -> void:
	n["speed"] = (n["draw"] as Vector2).distance_to(Vector2(to)) / RUSH_TIME
	n["pos"] = to


# The free tile within Cinder Step's reach that lies best away from the foes: as far as he likes to stand off, no further. His own if none is better.
func _far_tile(n: Dictionary) -> Vector2i:
	var reach := int(SkillData.find("cinder_step")["reach"])
	var near := foes().filter(func(f: Dictionary) -> bool: return game.cheb(f["pos"] - n["pos"]) <= reach + 6)
	var most := float(Data.OFF["ashcaller"][1]) - 0.5
	var away := func(t: Vector2i) -> float:
		var d := most
		for f: Dictionary in near:
			d = minf(d, Vector2(f["pos"] - t).length())
		return d
	var least: float = away.call(n["pos"]) + 1.0 if not marked(n["pos"]) else 1.5
	var all: Array = []
	for dy in range(-reach, reach + 1):
		for dx in range(-reach, reach + 1):
			var t: Vector2i = n["pos"] + Vector2i(dx, dy)
			var d: float = away.call(t)
			if d >= least and game.cheb(t - game.player) <= TETHER and not marked(t):
				all.append([d - 0.1 * Vector2(dx, dy).length(), t])
	all.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	var tried := 0
	for a: Array in all:
		if game.crew.may_stand(a[1]):
			if open(n["pos"], a[1]):
				return a[1]
			tried += 1
			if tried >= TRIES:
				break
	return n["pos"]


# Flashfire's turn has come, nobody is after him, and three foes or more stand close together: a path to where it reaches them, rather at the edge of
# them than in their midst.
func _goes_in(n: Dictionary, m: Dictionary) -> bool:
	if not "flashfire" in Data.DOES[m["id"]] or m["does"].left("flashfire") > 0.0 or float(n.get("in_t", 0.0)) > clock:
		return false
	n["in_t"] = clock + LOOKS
	var least := int(Data.BURN["foes"])
	if foes().size() < least or on_him(n) > 0 or _share(n) < float(Data.GUARD["under"]):
		return false
	var r: int = plain.flash_range()
	var far := int(Data.BURN["steps"])
	var all: Array = []
	for dy in range(-far, far + 1):
		for dx in range(-far, far + 1):
			var t: Vector2i = n["pos"] + Vector2i(dx, dy)
			var k := within(t, r)
			if k >= least and game.cheb(t - game.player) <= TETHER and not marked(t):
				all.append([10.0 * k - 3.0 * within(t, 1) - maxi(absi(dx), absi(dy)), t])
	all.sort_custom(func(a: Array, b: Array) -> bool: return a[0] > b[0])
	var tried := 0
	for a: Array in all:
		if a[1] != n["pos"] and game.crew.may_stand(a[1]):
			var way: Array[Vector2i] = game.crew.path_round(n["pos"], a[1])
			if way.size() > 1 and way[way.size() - 1] == a[1] and way.size() - 1 <= far + ROUND:
				n["path"] = Array(way.slice(1))
				n["in"] = true
				return true
			tried += 1
			if tried >= TRIES:
				break
	return false


# Bitter Mark, as the hero's own (main.use_ability): a fifth more from everyone, and the salt eats at it with her blow, not his (monsters.gd tick_mark).
func _mark(n: Dictionary, foe: Dictionary) -> void:
	var row: Dictionary = SkillData.find("bitter_mark")
	foe["mark_t"] = float(row["duration"])
	foe["salt_t"] = foe["mark_t"]
	foe["mark_more"] = float(row["more"])
	foe["mark_dps"] = game.party.blow(n) * float(row["dot"])
	foe["mark_acc"] = 0.0
	foe["mark_by"] = n["mate"]


# The clip begins, and his feet are still until it ends (npcs.gd crew_blow).
func _begin(n: Dictionary, clip: String, at) -> void:
	n["busy"] = true
	n["clip"] = clip
	n["victim"] = null
	n["hit_done"] = true      # the Strike's blow is not in it
	n["anim_t"] = 0.0
	(n["path"] as Array).clear()
	if at != null:
		_face(n, at)
	if clip == "Cast":
		game.sound.play_2d("cast", game.grid_to_screen(n["draw"]), SOFT)


func _land(b: Dictionary) -> void:
	var m: Dictionary = b["m"]
	if not m["alive"] or not is_instance_valid(m["spr"]):      # another blow was quicker, or its sector was put aside
		return
	if b["dmg"] <= 0:
		game.mobs.give_way(m, b["from"], START, false)
		return
	if b["id"] == "shoulder_rush" and not m["boss"]:      # (two Sellswords would hold a boss one second in six)
		m["stun_t"] = maxf(float(m.get("stun_t", 0.0)), plain.rush_stun())
	game.feedback.flash(m["spr"], Color(1.4, 0.85, 0.45) if b["id"] in ["firebolt", "flashfire"] else Color(1.5, 1.5, 1.5), game.mobs.monster_tint(m))
	game.mobs.give_way(m, b["from"], GIVES)      # (their plain blows push half as far and throw nobody; these come seldom)
	game.mobs.hurt_monster(m, b["dmg"], false, game.party.NUMBERS, false, true)


# ---- the mend

# Who is worst hurt under Data.MEND's share of their health within its reach: [null] the hero, always the first; [NPC]; [] nobody.
func worst(n: Dictionary) -> Array:
	var reach := int(Data.MEND["range"])
	var least := float(Data.MEND["under"])
	if not game.hero_dead and float(game.hero_hp) < least * game.max_hp() and game.cheb(game.player - n["pos"]) <= reach:
		return [null]
	var out: Array = []
	for w: Dictionary in game.run_back.standing():
		var share := float(w["npc"]["hp"]) / maxf(1.0, float(w["npc"]["hp_max"]))
		if share < least and game.cheb(w["npc"]["pos"] - n["pos"]) <= reach:
			least = share
			out = [w["npc"]]
	return out


# Brine Mend, as the hero's own: a quarter of the health of whoever it is, over its five seconds.
func _mend(n: Dictionary, who) -> void:
	var row: Dictionary = SkillData.find("brine_mend")
	var all := float(row["heal"]) * float(game.max_hp() if who == null else who["hp_max"])
	mends.append({"who": who, "left": all, "rate": all / float(row["duration"]), "acc": 0.0, "wait": game.fx.MEND_FLIES})
	game.fx.mend(n, who)
	if who == null:
		speak(game.party.of(n), _one_of("mends"))
	elif not is_same(who, n):
		speak(game.party.of(who), _one_of("mended"))


# One's mending goes on; true once it is over.
func _mend_on(d: Dictionary, delta: float) -> bool:
	var who = d["who"]
	if (game.hero_dead if who == null else int(who["hp"]) <= 0):
		return true
	if d["wait"] > 0.0:      # on its way to him
		d["wait"] -= delta
		if d["wait"] <= 0.0:
			game.add_floater(game.grid_to_screen(game.draw_grid if who == null else who["draw"]) + Vector2(0, -120), "+%d" % roundi(d["left"]), Color(0.6, 0.85, 0.75), false, true)
		return false
	var by := minf(float(d["left"]), float(d["rate"]) * delta)
	d["left"] -= by
	d["acc"] += by
	var whole := int(d["acc"] + 0.001)
	d["acc"] -= whole
	if who == null:
		game.hero_hp = mini(game.max_hp(), game.hero_hp + whole)
	else:
		who["hp"] = mini(who["hp_max"], int(who["hp"]) + whole)
	return float(d["left"]) <= 0.0


# ---------------------------------------------------------------- where he stands

# With a foe awake within `within` tiles he goes back, a few steps to the tile that is furthest from all of them, and not again for BACK s.
# Once the hero is down he stands and fights it out: the two who keep off wore a boss down between them for five minutes, and won 2 fights in 5 for a hero who had only stood there.
func _step_back(n: Dictionary, within: int) -> bool:
	if game.hero_dead:
		return false
	if float(n.get("back_t", 0.0)) > clock:
		return false
	var near := foes().filter(func(f: Dictionary) -> bool: return game.cheb(f["pos"] - n["pos"]) <= BACK_STEPS + 3)
	if not near.any(func(f: Dictionary) -> bool: return game.cheb(f["pos"] - n["pos"]) <= within):
		return false
	var nearest := func(t: Vector2i) -> float:
		var d := 99.0
		for f: Dictionary in near:
			d = minf(d, Vector2(f["pos"] - t).length())
		return d
	var now: float = nearest.call(n["pos"])
	var way := _way_to(n["pos"], BACK_STEPS, func(t: Vector2i, steps: int) -> float:
		return nearest.call(t) - now - 0.2 * steps if game.cheb(t - game.player) <= TETHER else -1.0)
	n["back_t"] = clock + (BACK if not way.is_empty() else 0.4)
	if way.is_empty():
		return false
	n["path"] = way
	n["backs"] = true
	return true


# The way, `most` steps or fewer, to the free tile `worth` (tile, steps) likes best, or [] if it likes none over 0. No step on a marked tile unless he starts on one.
func _way_to(from: Vector2i, most: int, worth: Callable) -> Array:
	var came := {from: from}
	var ring: Array[Vector2i] = [from]
	var best := from
	var liked := 0.0
	var on_mark := marked(from)
	for steps in range(1, most + 1):
		var next: Array[Vector2i] = []
		for t: Vector2i in ring:
			for d: Vector2i in Abilities.RING:
				var q := t + d
				if came.has(q) or not game.crew.may_stand(q) or (not on_mark and marked(q)):
					continue
				if d.x != 0 and d.y != 0 and (game.is_solid(t + Vector2i(d.x, 0)) or game.is_solid(t + Vector2i(0, d.y))):      # no corner is cut
					continue
				came[q] = t
				next.append(q)
				var w: float = worth.call(q, steps)
				if w > liked:
					liked = w
					best = q
		ring = next
	var out: Array = []
	while best != from:
		out.push_front(best)
		best = came[best]
	return out


# ---- a boss's marked tiles

# The marks a boss has laid that have not come down.
func _casts() -> Array:
	return game.monsters.filter(func(m: Dictionary) -> bool: return m["cast"] != null)


func marked(t: Vector2i) -> bool:
	return _casts().any(func(m: Dictionary) -> bool: return t in m["cast"]["tiles"])


# Whether one has seen boss `m`'s mark: each sees it a little after it is laid, now and then too late.
func _saw(n: Dictionary, m: Dictionary) -> bool:
	return game.mobs.BOSS_CAST_TIME - float(m["cast"]["t"]) >= float(m["cast"].get("sees", {}).get(n["mate"], 0.0))


# He will not set foot on `t`.
func shuns(n: Dictionary, t: Vector2i) -> bool:
	return not marked(n["pos"]) and _casts().any(func(m: Dictionary) -> bool: return t in m["cast"]["tiles"] and _saw(n, m))


# In a blow or a cast when he sees he stands on a mark: he breaks off, once the blow has landed.
func breaks_off(n: Dictionary) -> bool:
	return n["hit_done"] and on_seen_mark(n)


func on_seen_mark(n: Dictionary) -> bool:
	return _casts().any(func(m: Dictionary) -> bool: return n["pos"] in m["cast"]["tiles"] and _saw(n, m))


# On a mark he has seen: off it, the shortest way. Beside one: he waits until it has come down.
func _clears_out(n: Dictionary) -> bool:
	n["flees"] = false
	for m: Dictionary in _casts():
		if not _saw(n, m):
			continue
		var tiles: Array = m["cast"]["tiles"]
		var path: Array = n["path"]
		if n["pos"] in tiles:
			n["flees"] = true
			if path.is_empty() or marked(path[path.size() - 1]) or not game.crew.may_stand(path[0]):
				n["path"] = _way_to(n["pos"], 5, func(t: Vector2i, steps: int) -> float: return -1.0 if marked(t) else 10.0 - steps)
			return true
		if m["cast"]["kind"] == "slam" and not far_off(n) and game.cheb(n["pos"] - m["pos"]) <= 4:
			path.clear()
			_face(n, m["pos"])
			return true
	return false


# A boss marks its tiles (monsters.gd start_cast): each sees it in his own time, and one may say so.
func on_cast(boss: Dictionary) -> void:
	var up: Array = game.run_back.standing()
	var sees_it := {}
	for m: Dictionary in up:
		var when: Vector2 = Data.LATE if randf() < Data.LATE_ODDS else Data.SEES
		sees_it[m["id"]] = randf_range(when.x, when.y)
	boss["cast"]["sees"] = sees_it
	if not up.is_empty() and randf() < 0.6:
		speak(up[randi() % up.size()], _one_of("slam" if boss["cast"]["kind"] == "slam" else "embers"))


# Whom the embers fall on: the hero as likely as each of the others who stand with him (null: the hero).
func one_of_four() -> Variant:
	var all: Array = game.run_back.standing().map(func(m: Dictionary) -> Dictionary: return m["npc"])
	if not game.hero_dead:
		all.append(null)
	return all[randi() % all.size()] if not all.is_empty() else null


# ---------------------------------------------------------------- what they say

func _one_of(what: String) -> String:
	var lines: Array = Chatter.PARTY[what]
	return lines[randi() % lines.size()]


# One line in Chatter.PARTY_QUIET s, whoever it is; one that comes too soon is not said, or (`waits`) said when its time comes.
# In the chat alone: over his head the words ran across the fight, the banner and their own bars (the Lookout).
func speak(m: Dictionary, line: String, waits := false) -> void:
	if quiet_t <= 0.0:
		game.party._say(m, line, false)
	elif waits:
		kept = [m, line, Chatter.PARTY_QUIET + 1.0]


# The boss is dead (party.boss_down).
func won() -> void:
	var up: Array = game.run_back.standing()
	if not up.is_empty() and not game.hero_dead:
		speak(up[randi() % up.size()], _one_of("won"), true)
