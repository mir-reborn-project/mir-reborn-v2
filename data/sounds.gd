# Combat sounds (T39). Each id lists its variant files in `sounds/` (the slots, like the
# PNGs); "db" is the volume. An id that is missing drops `_<part>` from its end
# (cry_cave_rat -> cry_cave -> cry). Credits: sounds/CREDITS.md.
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
}
