# Sounds (T39 combat, T40 town and ambience). Each id lists its variant files in `sounds/` (the
# slots, like the PNGs); "db" is the volume. An id that is missing drops `_<part>` from its end
# (cry_cave_rat -> cry_cave -> cry). "pitch": how far a play may shift the pitch (default 0.06;
# bells keep theirs). "loop": a bed, played under everything by an ambience (below).
# tools/gen_sounds.py builds the T40 files; credits: sounds/CREDITS.md.
extends RefCounted

const SOUNDS := {
	"swing": {"files": ["swing_1", "swing_2", "swing_3"], "db": -6.0},
	"hit": {"files": ["hit_1", "hit_2", "hit_3"], "db": -3.0},
	"hero_hurt": {"files": ["hero_hurt_1", "hero_hurt_2", "hero_hurt_3"], "db": -3.0},
	"cry": {"files": ["cry_1", "cry_2", "cry_3"], "db": -6.0},
	"death": {"files": ["death_1", "death_2", "death_3"], "db": -4.0},
	"cry_fox": {"files": ["cry_fox_1", "cry_fox_2"], "db": -6.0},
	"death_fox": {"files": ["death_fox_1", "death_fox_2"], "db": -4.0},
	"cry_skeleton": {"files": ["cry_skeleton_1", "cry_skeleton_2", "cry_skeleton_3"], "db": -6.0},
	"death_skeleton": {"files": ["death_skeleton_1", "death_skeleton_2", "death_skeleton_3"], "db": -4.0},
	"cry_hollow_mother": {"files": ["cry_hollow_mother_1", "cry_hollow_mother_2", "cry_hollow_mother_3"], "db": -2.0},
	"death_hollow_mother": {"files": ["death_hollow_mother_1", "death_hollow_mother_2"], "db": -1.0},
	"cast": {"files": ["cast_1", "cast_2"], "db": -6.0},
	"boss_cast": {"files": ["boss_cast_1", "boss_cast_2"], "db": -2.0},
	"level_up": {"files": ["level_up_1", "level_up_2"], "db": -6.0},
	# town effects (T40)
	"coins": {"files": ["coins_1", "coins_2", "coins_3"], "db": -8.0},
	"pickup": {"files": ["pickup_1", "pickup_2"], "db": -8.0},
	"door": {"files": ["door_1", "door_2"], "db": -6.0},
	# beds (T40): seamless loops, played BED_DB (sound.gd) under this "db"
	"harbour": {"files": ["harbour_1"], "db": 0.0, "loop": true},
	"murmur": {"files": ["murmur_1"], "db": 0.0, "loop": true},
	"crowd": {"files": ["crowd_1"], "db": 0.0, "loop": true},     # the tavern's hubbub (murmur, layered and dulled)
	"woods": {"files": ["woods_1"], "db": 0.0, "loop": true},
	"wind": {"files": ["wind_1"], "db": 0.0, "loop": true},
	"crickets": {"files": ["crickets_1"], "db": 0.0, "loop": true},
	"cave": {"files": ["cave_1"], "db": 0.0, "loop": true},
	"chant": {"files": ["chant_1"], "db": 0.0, "loop": true},
	"hearth": {"files": ["hearth_1"], "db": 0.0, "loop": true},
	# the province's countries (T68)
	"heath": {"files": ["heath_1"], "db": 0.0, "loop": true},
	"marsh": {"files": ["marsh_1"], "db": 0.0, "loop": true},
	"barrows": {"files": ["barrows_1"], "db": 0.0, "loop": true},
	# the inn's pianist: a looping "sound_spots" emitter at the piano, at this "db" (no BED_DB)
	"piano": {"files": ["piano_1"], "db": -10.0, "loop": true, "pitch": 0.0},
	# spot sounds (T40): dropped round the listener by an ambience, or by a map's "sound_spots"
	"gull": {"files": ["gull_1", "gull_2", "gull_3", "gull_4", "gull_5"], "db": -14.0},
	"bell": {"files": ["bell_1", "bell_2"], "db": -13.0, "pitch": 0.0},
	"shipbell": {"files": ["shipbell_1"], "db": -18.0, "pitch": 0.0},
	"owl": {"files": ["owl_1", "owl_2", "owl_3"], "db": -15.0, "pitch": 0.03},
	"dog": {"files": ["dog_1", "dog_2"], "db": -18.0},
	"anvil": {"files": ["anvil_1", "anvil_2", "anvil_3"], "db": -9.0},
	"drip": {"files": ["drip_1", "drip_2", "drip_3"], "db": -12.0},
	"lark": {"files": ["lark_1", "lark_2"], "db": -16.0, "pitch": 0.04},
	"curlew": {"files": ["curlew_1", "curlew_2"], "db": -15.0, "pitch": 0.04},
	"crow": {"files": ["crow_1", "crow_2", "crow_3"], "db": -14.0},
	"farbell": {"files": ["bell_1", "bell_2"], "db": -26.0, "pitch": 0.0},
	"clink": {"files": ["clink_1", "clink_2", "clink_3"], "db": -16.0},
}

# What a map, or a zone of it, sounds like (T40; the "ambience" keys in data/maps.gd).
# "layers": [bed id, db] loops that crossfade in (db on top of the bed's own);
# "spots": [id, shortest, longest gap in seconds] sounds started at random round the listener.
const AMBIENCES := {
	"town_day": {"layers": [["harbour", 0.0], ["murmur", -3.0]],
		"spots": [["gull", 4.0, 12.0], ["bell", 50.0, 120.0], ["dog", 25.0, 70.0], ["shipbell", 40.0, 100.0]]},
	"town_night": {"layers": [["harbour", 0.0], ["crickets", -8.0]],
		"spots": [["owl", 25.0, 60.0], ["dog", 40.0, 110.0], ["bell", 120.0, 240.0]]},
	"wilds_day": {"layers": [["woods", 0.0], ["wind", -9.0]], "spots": []},
	"wilds_night": {"layers": [["wind", -5.0], ["crickets", -4.0]], "spots": [["owl", 12.0, 32.0]]},
	"shore_day": {"layers": [["harbour", 2.0], ["wind", -6.0]], "spots": [["gull", 3.0, 9.0]]},
	"shore_night": {"layers": [["harbour", 2.0], ["wind", -4.0]], "spots": [["owl", 40.0, 90.0]]},
	"heath_day": {"layers": [["heath", 0.0]], "spots": [["lark", 5.0, 14.0], ["crow", 40.0, 90.0]]},
	"heath_night": {"layers": [["heath", -2.0], ["crickets", -12.0]], "spots": [["owl", 25.0, 60.0]]},
	"marsh_day": {"layers": [["marsh", 0.0]], "spots": [["curlew", 6.0, 16.0], ["gull", 20.0, 50.0]]},
	"marsh_night": {"layers": [["marsh", 1.0]], "spots": [["owl", 30.0, 70.0]]},
	"barrows_day": {"layers": [["barrows", 0.0]], "spots": [["crow", 8.0, 24.0], ["farbell", 70.0, 150.0]]},
	"barrows_night": {"layers": [["barrows", 0.0]], "spots": [["owl", 15.0, 40.0], ["farbell", 70.0, 150.0]]},
	"cave": {"layers": [["cave", 0.0], ["chant", -2.0]], "spots": [["drip", 2.5, 8.0]]},
	"cave_wet": {"layers": [["cave", 0.0], ["chant", -2.0]], "spots": []},   # T146: the drips are heard where they land (air.gd)
	"indoor": {"layers": [["hearth", -2.0]], "spots": []},
	"tavern": {"layers": [["hearth", 2.0], ["crowd", 0.0]], "spots": [["clink", 3.0, 8.0]]},
}
