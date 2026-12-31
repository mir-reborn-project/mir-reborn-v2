# The dungeons' light (owner, 2026-12-31: "the lighting for the dungeons some kind of self glowing crystal"): what crystals.gd reads, by
# map id. A map listed here has crystals where its torches were, and its drop-offs lit from underneath.
#   "light"  the colour a crystal throws on the stone and on whoever passes
#   "tint"   over the rendered crystal (its dungeon's hue is in the render), so each floor's is its own
#   "under"  the light rising from under the floor's near edges (past 1 in the Warrens: red light looks darker than blue-green does)
extends RefCounted

const LOOKS := {
	# the Warrens: warm, redder the deeper
	"warrens": {"light": Color(1.0, 0.74, 0.4), "tint": Color(1.0, 1.0, 1.0), "under": Color(1.35, 0.78, 0.3)},
	"warrens_2": {"light": Color(1.0, 0.66, 0.34), "tint": Color(1.0, 0.88, 0.8), "under": Color(1.4, 0.7, 0.24)},
	"warrens_3": {"light": Color(1.0, 0.56, 0.3), "tint": Color(1.0, 0.7, 0.58), "under": Color(1.5, 0.58, 0.18)},
	"warrens_den": {"light": Color(1.0, 0.54, 0.3), "tint": Color(1.0, 0.68, 0.56), "under": Color(1.5, 0.55, 0.17)},
	# the Hollow Deep: cold, from sea-green to deep blue
	"hollow": {"light": Color(0.56, 1.0, 0.82), "tint": Color(0.85, 1.0, 0.76), "under": Color(0.26, 0.9, 0.66)},
	"hollow_2": {"light": Color(0.52, 0.96, 0.9), "tint": Color(0.88, 1.0, 0.88), "under": Color(0.22, 0.82, 0.74)},
	"hollow_3": {"light": Color(0.46, 0.88, 1.0), "tint": Color(0.88, 0.92, 1.0), "under": Color(0.18, 0.7, 0.86)},
	"hollow_4": {"light": Color(0.48, 0.76, 1.0), "tint": Color(0.72, 0.8, 1.05), "under": Color(0.2, 0.52, 0.95)},
	"hollow_chamber": {"light": Color(0.52, 0.72, 1.0), "tint": Color(0.7, 0.74, 1.1), "under": Color(0.24, 0.46, 1.0)},
}
