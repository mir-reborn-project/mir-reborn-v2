"""T120: the abilities' icons, rendered in Blender (PLAN's T120). One icon for each of the nine abilities
(`data/talents.gd` rows with "ability": true), drawn by hud.gd inside the skill rings in place of their names.

    python3 tools/render_icons.py                     # all nine -> ui/icon_<id>.png
    python3 tools/render_icons.py --only cleave       # just these
    python3 tools/render_icons.py --sheet out.png     # also a sheet: each icon in the big and the small ring

Each icon is a rune that pictures its ability (owner, 2026-12-10: "rune art that shows pictorial representation of
the ability"): a few strokes (the blade and its arc for Cleave, a cracked shield for Iron Skin, the charge's
chevrons for Shoulder Rush, the comet for Firebolt, the ring of flames for Flashfire, a flame in its circling ash for
Ash Ward, the bound crystal thrown for Salt Charm, the drop for Brine Mend, a skull in a tricorn over crossed cutlasses for
the Drowned Captain), cut as a groove into a disc of dark stone (a Poly Haven photo and its displacement, CC0) and inlaid
with worn gold tubes, lit by one sun from the upper left like the HUD. The groove's floor glows faintly in the
class's colour (crimson, ember, sea), so the nine are told apart by shape first, colour second. Nothing is drawn
flat: the strokes are only the paths the groove and the gold follow.
Rendered at 2x the big ring's inner disc (`hud.gd` draws an icon over 0.74 of its ring: 111 px big, 77 px small).
"""
import argparse
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_device  # noqa: E402
from render_fx import nodes, math_node, link, lin, image_node, TMP, TAU  # noqa: E402

ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "ui")
PX = 224                 # 2x the big ring's icon (150 * 0.74)
DISC = 0.465             # the stone disc's radius, of the icon's width: inside the ring's inner gold rule
RIM = 0.405              # where its edge starts rounding down into the ring
R = 0.024                # a main stroke's gold radius (unit = the icon's width)
GAP = 0.008              # the groove's floor beside the gold
WALL = 0.012             # the groove's sloped wall
DEPTH = 0.024            # how deep the groove is cut
N = 361                  # stone grid vertices a side
FLAT = 0.55               # the inlay's height over its width: set flat into the groove, not round piping
CAPTAIN_HAT = os.environ.get("CAPTAIN_HAT", "patch")   # the Captain: "patch" (Gate 14, the owner's pick), "tricorn" (the owner's picture) or "none"
WEIGHT = 1.4             # every stroke's radius, so the small rings still read
SELL, ASH, SALT = (0.75, 0.05, 0.05), (1.0, 0.44, 0.08), (0.14, 0.43, 0.52)   # fury, cinders, tithe


# ---------------------------------------------------------------- the runes: strokes in unit (u right, v down)
def arc(cx, cy, r, a0, a1, n=48):
    """Points on a circle, angles in degrees on screen (v down: 270 is up)."""
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def bez(p0, p1, p2, p3, n=24):
    out = []
    for t in np.linspace(0, 1, n):
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def S(pts, r=R, r_end=None, closed=False, hollow=False):
    """A stroke: its points, its gold radius at the start and the end, whether it closes on itself, and whether its
    inside is cut out (hollow: a deep dark pit ringed by the gold, as a skull's sockets)."""
    return {"pts": pts, "r": r * WEIGHT, "r_end": (r if r_end is None else r_end) * WEIGHT, "closed": closed or hollow,
            "hollow": hollow}


def dot(u, v, r):
    return {"pts": [(u, v)], "r": r * WEIGHT, "r_end": r * WEIGHT, "closed": False}


def flame(cx, base, tip, w, lean=0.03):
    """A flame's outline: a teardrop from its base up to a leaning tip."""
    left = bez((cx, base), (cx - w, base - 0.03), (cx - w * 0.9, base - (base - tip) * 0.55), (cx + lean, tip))
    right = bez((cx + lean, tip), (cx + w * 0.45, tip + (base - tip) * 0.35), (cx + w, base - 0.06), (cx, base))
    return left + right[1:]


def rune_cleave():
    """The bronze blade raised across the disc and its half-moon swing behind it."""
    return [S(arc(0.5, 0.52, 0.34, 158, 300), 0.020, 0.008),
            S(arc(0.5, 0.52, 0.265, 175, 288), 0.013, 0.006),
            S([(0.375, 0.655), (0.70, 0.33)], 0.027, 0.010),
            S([(0.30, 0.585), (0.445, 0.73)], 0.021),
            S([(0.375, 0.655), (0.29, 0.74)], 0.018),
            dot(0.27, 0.76, 0.030)]


def rune_iron_skin():
    """A heater shield, a crack down its face."""
    right = bez((0.5, 0.25), (0.62, 0.29), (0.70, 0.26), (0.71, 0.30)) + bez((0.71, 0.30), (0.72, 0.52), (0.64, 0.68), (0.5, 0.77))[1:]
    left = [(1 - u, v) for u, v in reversed(right)]
    return [S(right + left[1:-1], 0.025, closed=True),
            S([(0.48, 0.33), (0.545, 0.43), (0.465, 0.52), (0.55, 0.61), (0.50, 0.69)], 0.015, 0.009)]


def rune_shoulder_rush():
    """The charge: two chevrons driving right, the dust lines behind them, the blow at the front."""
    return [S([(0.50, 0.29), (0.71, 0.50), (0.50, 0.71)], 0.027),
            S([(0.355, 0.34), (0.515, 0.50), (0.355, 0.66)], 0.020),
            S([(0.30, 0.41), (0.17, 0.41)], 0.014, 0.006),
            S([(0.28, 0.50), (0.12, 0.50)], 0.015, 0.006),
            S([(0.30, 0.59), (0.17, 0.59)], 0.014, 0.006),
            S([(0.765, 0.42), (0.815, 0.36)], 0.012, 0.006),
            S([(0.785, 0.50), (0.86, 0.50)], 0.013, 0.006),
            S([(0.765, 0.58), (0.815, 0.64)], 0.012, 0.006)]


def rune_firebolt():
    """A comet of fire flying up to the right: its burning head and three trails."""
    c, rr = (0.625, 0.375), 0.095
    d, p = np.array([0.7071, -0.7071]), np.array([0.7071, 0.7071])
    out = [S(arc(c[0], c[1], rr, 0, 360, 64), 0.024, closed=True),
           S(flame(c[0], c[1] + 0.05, c[1] - 0.055, 0.035, 0.012), 0.011, closed=True)]
    for o, ln, r in ((-0.075, 0.20, 0.016), (0.0, 0.31, 0.021), (0.075, 0.20, 0.016)):
        a = np.array(c) - d * (rr + 0.035) + p * o
        b = a - d * ln
        out.append(S([tuple(a), tuple(b)], r, 0.006))
    return out


def rune_flashfire():
    """The pillar's fall seen from above: a ring of fire, and its flames rolling out round it."""
    out = [S(arc(0.5, 0.5, 0.115, 0, 360, 64), 0.024, closed=True), dot(0.5, 0.5, 0.040)]
    for k in range(6):
        a0 = k * 60 + 30
        pts = []
        for t in np.linspace(0, 1, 16):
            rr = 0.175 + 0.165 * t
            a = math.radians(a0 + 20 * t * t)
            pts.append((0.5 + rr * math.cos(a), 0.5 + rr * math.sin(a)))
        out.append(S(pts, 0.021, 0.006))
    return out


def rune_ash_ward():
    """A flame held in the strands of ash that circle it."""
    out = [S(flame(0.5, 0.66, 0.33, 0.12, 0.02), 0.022, closed=True)]
    for a0 in (150, 330):            # two strands whirling out round it, thin at their tails
        pts = []
        for t in np.linspace(0, 1, 48):
            rr = 0.205 + 0.13 * t
            a = math.radians(a0 + 215 * t)
            pts.append((0.5 + rr * math.cos(a), 0.5 + rr * 0.94 * math.sin(a)))
        out.append(S(pts, 0.007, 0.021))
    return out


def rune_salt_charm():
    """The salt crystal bound in its cord, thrown: the arc it flies on dotted behind it."""
    hexa = [(0.565, 0.25), (0.655, 0.37), (0.635, 0.61), (0.52, 0.74), (0.43, 0.63), (0.45, 0.38)]
    return [S(hexa, 0.023, closed=True),
            S([(0.40, 0.475), (0.695, 0.525)], 0.016),
            S(bez((0.695, 0.525), (0.77, 0.55), (0.80, 0.62), (0.77, 0.70)), 0.014, 0.006),
            dot(0.30, 0.335, 0.020), dot(0.235, 0.47, 0.026)]


def rune_brine_mend():
    """A drop of brine, a wave in it, smaller drops rising round it."""
    drop = []
    for t in np.linspace(0, 2 * math.pi, 80):
        drop.append((0.5 + 0.185 * math.sin(t) * math.sin(t / 2) ** 0.9, 0.23 + 0.52 * (1 - math.cos(t)) / 2))
    wave = [(u, 0.585 + 0.022 * math.sin((u - 0.385) / 0.23 * 2 * math.pi)) for u in np.linspace(0.385, 0.615, 24)]
    return [S(drop[:-1], 0.025, closed=True), S(wave, 0.013),
            dot(0.24, 0.66, 0.026), dot(0.205, 0.50, 0.020), dot(0.25, 0.355, 0.015),
            dot(0.76, 0.60, 0.022), dot(0.795, 0.445, 0.016)]


def ellipse(cx, cy, rx, ry, tilt=0.0, n=36):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return [(cx + rx * math.cos(a) + tilt * (ry * math.sin(a)), cy + ry * math.sin(a)) for a in t]


def mirror(pts):
    return [(1 - u, v) for u, v in pts]


def cutlass(sx):
    """A cutlass laid from its hilt at the bottom (left for sx 1) up across to its tip: a curved blade, a knuckle bow."""
    m = (lambda pts: pts) if sx > 0 else mirror
    blade = m(bez((0.335, 0.765), (0.48, 0.745), (0.66, 0.69), (0.815, 0.575)))
    grip = m([(0.335, 0.765), (0.29, 0.785)])
    bow = m(bez((0.345, 0.735), (0.37, 0.80), (0.32, 0.825), (0.285, 0.79)))
    guard = m([(0.32, 0.735), (0.35, 0.79)])
    return [S(blade, 0.019, 0.006), S(grip, 0.015), S(bow, 0.009), S(guard, 0.011), dot(*m([(0.283, 0.788)])[0], 0.016)]


def rune_bind_drowned():
    """The Drowned Captain (owner, T120: "a skull with a pirate hat"; more of a skull, crossbones; the low hats read as a
    cowboy's or a rice hat, so the owner sent a picture of what he meant: a skull under a big tricorn, crossed
    cutlasses under it). The tricorn ("tricorn") is wider than the skull and comes down to its brow: its top two
    humps with a dip between (the turned-up brim), its side corners swept out over the temples, a small skull mark
    on its front. "patch" (an eyepatched skull over crossbones) and "none" (the bare skull) are the earlier picks."""
    face = (bez((0.355, 0.365), (0.325, 0.42), (0.33, 0.50), (0.385, 0.555)) +
            bez((0.385, 0.555), (0.395, 0.62), (0.44, 0.665), (0.50, 0.665))[1:])
    face = face + mirror(list(reversed(face)))[1:]
    eyes = [S(ellipse(0.435, 0.47, 0.05, 0.044, -0.25), 0.012, hollow=True),
            S(ellipse(0.565, 0.47, 0.05, 0.044, 0.25), 0.012, hollow=True)]
    if CAPTAIN_HAT == "tricorn":
        top = (bez((0.17, 0.405), (0.20, 0.30), (0.26, 0.175), (0.365, 0.17)) +
               bez((0.365, 0.17), (0.43, 0.165), (0.47, 0.19), (0.50, 0.205))[1:])
        low = (bez((0.83, 0.405), (0.77, 0.37), (0.71, 0.345), (0.66, 0.35)) +
               bez((0.66, 0.35), (0.60, 0.31), (0.53, 0.30), (0.50, 0.30))[1:])
        hat = top + mirror(list(reversed(top)))[1:] + low[1:] + mirror(list(reversed(low)))[1:-1]
        mark = [dot(0.5, 0.228, 0.013), S([(0.478, 0.245), (0.522, 0.275)], 0.006), S([(0.522, 0.245), (0.478, 0.275)], 0.006)]
        out = [S(hat, 0.018, closed=True), S(face, 0.017)] + mark + eyes + cutlass(1) + cutlass(-1)
    else:                             # the bare skull ("patch": an eyepatch on its strap): its dome closes the face
        dome = bez((0.355, 0.365), (0.30, 0.26), (0.39, 0.175), (0.50, 0.175))
        dome = dome + mirror(list(reversed(dome)))[1:]
        out = [S(dome + list(reversed(face))[1:-1], 0.019, closed=True)]
        if CAPTAIN_HAT == "patch":
            out += [dot(0.437, 0.478, 0.036), S([(0.46, 0.452), (0.535, 0.36), (0.635, 0.255)], 0.009),
                    S([(0.405, 0.49), (0.34, 0.52)], 0.009), eyes[1]]
        else:
            out += eyes
        for sx in (1, -1):               # the crossbones, a knuckle of two knobs at each end
            a = np.array([0.5 - sx * 0.185, 0.66])
            b = np.array([0.5 + sx * 0.185, 0.81])
            out.append(S([tuple(a), tuple(b)], 0.016))
            d = (b - a) / np.linalg.norm(b - a)
            n = np.array([-d[1], d[0]])
            for e, k in ((a, -1), (b, 1)):
                for side in (1, -1):
                    q = e + d * k * 0.012 + n * side * 0.019
                    out.append(dot(q[0], q[1], 0.017))
    out += [S([(0.483, 0.567), (0.50, 0.528), (0.517, 0.567)], 0.009, hollow=True),
            S([(0.43, 0.598), (0.57, 0.598)], 0.009), S([(0.445, 0.632), (0.555, 0.632)], 0.008)]
    out += [S([(x, 0.59), (x, 0.638)], 0.006) for x in (0.465, 0.50, 0.535)]
    return out


ICONS = {   # ability id -> (rune, class colour)
    "cleave": (rune_cleave, SELL), "iron_skin": (rune_iron_skin, SELL), "shoulder_rush": (rune_shoulder_rush, SELL),
    "firebolt": (rune_firebolt, ASH), "flashfire": (rune_flashfire, ASH), "ash_ward": (rune_ash_ward, ASH),
    "salt_charm": (rune_salt_charm, SALT), "brine_mend": (rune_brine_mend, SALT), "bind_drowned": (rune_bind_drowned, SALT),
}


# ---------------------------------------------------------------- the groove

# ---------------------------------------------------------------- T127: the three new abilities and the nine passives
def rune_sunder():
    """The blade driven straight down into the floor, the floor breaking out from its point."""
    return [S([(0.5, 0.17), (0.5, 0.60)], 0.026, 0.012), S([(0.39, 0.25), (0.61, 0.25)], 0.020),
            S([(0.5, 0.25), (0.5, 0.13)], 0.017), dot(0.5, 0.115, 0.024),
            S([(0.20, 0.66), (0.42, 0.66)], 0.016, 0.008), S([(0.58, 0.66), (0.80, 0.66)], 0.008, 0.016),
            S([(0.5, 0.62), (0.43, 0.72), (0.37, 0.80)], 0.016, 0.006), S([(0.5, 0.62), (0.55, 0.73), (0.64, 0.79)], 0.016, 0.006),
            S([(0.5, 0.63), (0.5, 0.75), (0.49, 0.84)], 0.013, 0.006)]


def rune_cinder_step():
    """The step through ash: a figure's arc leaping right, ash falling where it left, a flame where it lands."""
    leap = bez((0.25, 0.68), (0.34, 0.30), (0.62, 0.26), (0.70, 0.55))
    return [S(leap, 0.010, 0.022), S(flame(0.71, 0.75, 0.53, 0.085, 0.02), 0.020, closed=True),
            dot(0.22, 0.72, 0.024), dot(0.29, 0.79, 0.018), dot(0.18, 0.62, 0.016), dot(0.21, 0.84, 0.014), dot(0.33, 0.70, 0.013)]


def rune_bitter_mark():
    """The mark: a ring of salt round a crystal, four cuts closing on it (a foe singled out for every blow)."""
    hexa = [(0.5 + 0.085 * math.cos(math.radians(a)), 0.5 + 0.11 * math.sin(math.radians(a))) for a in range(-90, 270, 60)]
    out = [S(arc(0.5, 0.5, 0.25, 0, 360, 72), 0.019, closed=True), S(hexa, 0.016, closed=True)]
    for a in (45, 135, 225, 315):
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(S([(0.5 + 0.39 * c, 0.5 + 0.39 * sn), (0.5 + 0.30 * c, 0.5 + 0.30 * sn)], 0.020, 0.009))
    return out


def rune_heavy_hand():
    """Every fourth blow doubled: three cuts and a fourth, heavy, with its burst."""
    out = [S([(x, 0.40), (x, 0.66)], 0.016, 0.008) for x in (0.24, 0.34, 0.44)]
    out += [S([(0.62, 0.28), (0.62, 0.74)], 0.030, 0.014)]
    for a in (200, 240, 300, 340):
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(S([(0.62 + 0.10 * c, 0.27 + 0.10 * sn), (0.62 + 0.17 * c, 0.27 + 0.17 * sn)], 0.012, 0.005))
    return out


def rune_hold_the_line():
    """The line held: a wall of three shields, and the press of foes against it (chevrons)."""
    out = [S([(0.18, 0.62), (0.82, 0.62)], 0.020)]
    for x in (0.30, 0.5, 0.70):
        out.append(S([(x - 0.075, 0.47), (x + 0.075, 0.47), (x + 0.07, 0.62), (x, 0.70), (x - 0.07, 0.62)], 0.014, closed=True))
    out += [S([(x - 0.06, 0.25), (x, 0.33), (x + 0.06, 0.25)], 0.014) for x in (0.32, 0.5, 0.68)]
    return out


def rune_spoils_of_war():
    """A kill's due: a drop of blood over a laid blade, a cross of mending in the drop."""
    drop = []
    for t in np.linspace(0, 2 * math.pi, 64):
        drop.append((0.5 + 0.14 * math.sin(t) * math.sin(t / 2) ** 0.9, 0.18 + 0.40 * (1 - math.cos(t)) / 2))
    return [S(drop[:-1], 0.020, closed=True), S([(0.5, 0.40), (0.5, 0.52)], 0.011), S([(0.445, 0.46), (0.555, 0.46)], 0.011),
            S([(0.20, 0.72), (0.70, 0.72)], 0.020, 0.008), S([(0.70, 0.72), (0.80, 0.72)], 0.008, 0.004),
            S([(0.26, 0.66), (0.26, 0.78)], 0.014), dot(0.17, 0.72, 0.020)]


def rune_flame_script():
    """A scroll held open, a flame written on it."""
    top = bez((0.24, 0.30), (0.40, 0.25), (0.60, 0.35), (0.76, 0.30))
    low = bez((0.24, 0.72), (0.40, 0.67), (0.60, 0.77), (0.76, 0.72))
    return [S(top, 0.018), S(low, 0.018), S(arc(0.24, 0.335, 0.035, 90, 400, 24), 0.012),
            S(arc(0.76, 0.685, 0.035, 270, 580, 24), 0.012), S([(0.27, 0.32), (0.27, 0.69)], 0.010),
            S([(0.73, 0.32), (0.73, 0.69)], 0.010), S(flame(0.5, 0.64, 0.38, 0.075, 0.015), 0.016, closed=True)]


def rune_far_burning():
    """A spell's reach: rings going out from the hand, the flame far off at their edge."""
    return [dot(0.24, 0.74, 0.030), S(arc(0.24, 0.74, 0.20, 278, 352, 24), 0.012, 0.012),
            S(arc(0.24, 0.74, 0.33, 280, 350, 32), 0.012), S(arc(0.24, 0.74, 0.46, 284, 346, 40), 0.012),
            S(flame(0.70, 0.40, 0.17, 0.075, 0.02), 0.019, closed=True)]


def rune_ashen_hide():
    """A shield of ash in broken strands, an ember held in it."""
    right = bez((0.5, 0.24), (0.62, 0.28), (0.70, 0.26), (0.71, 0.30)) + bez((0.71, 0.30), (0.72, 0.52), (0.64, 0.68), (0.5, 0.77))[1:]
    left = [(1 - u, v) for u, v in reversed(right)]
    out = []
    pts = right + left[1:]
    for a in range(0, len(pts) - 6, 9):
        out.append(S(pts[a:a + 7], 0.015, 0.009))
    out += [S(flame(0.5, 0.60, 0.40, 0.06, 0.01), 0.014, closed=True)]
    return out


def rune_lingering_salt():
    """An hourglass, its salt slow to run."""
    return [S([(0.32, 0.22), (0.68, 0.22)], 0.020), S([(0.32, 0.80), (0.68, 0.80)], 0.020),
            S(bez((0.36, 0.23), (0.36, 0.42), (0.47, 0.46), (0.485, 0.51)), 0.014),
            S(bez((0.64, 0.23), (0.64, 0.42), (0.53, 0.46), (0.515, 0.51)), 0.014),
            S(bez((0.485, 0.51), (0.47, 0.56), (0.36, 0.60), (0.36, 0.79)), 0.014),
            S(bez((0.515, 0.51), (0.53, 0.56), (0.64, 0.60), (0.64, 0.79)), 0.014),
            dot(0.44, 0.33, 0.014), dot(0.5, 0.36, 0.016), dot(0.56, 0.33, 0.014), dot(0.5, 0.57, 0.010),
            dot(0.5, 0.63, 0.010), dot(0.44, 0.74, 0.016), dot(0.5, 0.71, 0.018), dot(0.56, 0.74, 0.016)]


def rune_brine_blood():
    """A heart with the sea's wave in it."""
    side = bez((0.5, 0.36), (0.42, 0.22), (0.20, 0.26), (0.22, 0.45)) + bez((0.22, 0.45), (0.24, 0.58), (0.40, 0.68), (0.5, 0.78))[1:]
    heart = side + mirror(list(reversed(side)))[1:-1]
    wave = [(u, 0.50 + 0.03 * math.sin((u - 0.33) / 0.34 * 3 * math.pi)) for u in np.linspace(0.33, 0.67, 30)]
    return [S(heart, 0.022, closed=True), S(wave, 0.013)]


def rune_tithe_of_the_dead():
    """A skull, and what it pays rising off it: three motes."""
    face = (bez((0.36, 0.48), (0.34, 0.55), (0.36, 0.62), (0.41, 0.66)) + bez((0.41, 0.66), (0.42, 0.72), (0.46, 0.76), (0.5, 0.76))[1:])
    face = face + mirror(list(reversed(face)))[1:]
    dome = bez((0.36, 0.48), (0.32, 0.36), (0.41, 0.30), (0.5, 0.30))
    dome = dome + mirror(list(reversed(dome)))[1:]
    eyes = [S(ellipse(0.44, 0.55, 0.04, 0.035, -0.2), 0.010, hollow=True), S(ellipse(0.56, 0.55, 0.04, 0.035, 0.2), 0.010, hollow=True)]
    return [S(dome + list(reversed(face))[1:-1], 0.018, closed=True)] + eyes + [
        S([(0.47, 0.70), (0.53, 0.70)], 0.008), dot(0.5, 0.21, 0.020), dot(0.42, 0.15, 0.014), dot(0.58, 0.13, 0.012)]


PASSIVE_ICONS = {   # passive id -> (rune, class colour): drawn in train_ui.gd's smaller round frame, never on the HUD
    "heavy_hand": (rune_heavy_hand, SELL), "hold_the_line": (rune_hold_the_line, SELL), "spoils_of_war": (rune_spoils_of_war, SELL),
    "flame_script": (rune_flame_script, ASH), "far_burning": (rune_far_burning, ASH), "ashen_hide": (rune_ashen_hide, ASH),
    "lingering_salt": (rune_lingering_salt, SALT), "brine_blood": (rune_brine_blood, SALT),
    "tithe_of_the_dead": (rune_tithe_of_the_dead, SALT),
}
ICONS.update({"sunder": (rune_sunder, SELL), "cinder_step": (rune_cinder_step, ASH), "bitter_mark": (rune_bitter_mark, SALT)})
ICONS.update(PASSIVE_ICONS)


def segments(strokes, step=0.004):
    """Every stroke resampled into segments (a, b, radius), unit coords."""
    out = []
    for s in strokes:
        pts = [np.array(p, float) for p in s["pts"]]
        if s["closed"]:
            pts = pts + [pts[0]]
        if len(pts) == 1:
            out.append((pts[0], pts[0], s["r"]))
            continue
        ln = np.cumsum([0] + [np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])])
        total = max(ln[-1], 1e-6)
        dense = []
        for a, b, l0, l1 in zip(pts, pts[1:], ln, ln[1:]):
            n = max(1, int((l1 - l0) / step))
            for i in range(n):
                t = i / n
                dense.append((a + (b - a) * t, l0 + (l1 - l0) * t))
        dense.append((pts[-1], total))
        for (a, la), (b, lb) in zip(dense, dense[1:]):
            f = 0.5 * (la + lb) / total
            out.append((a, b, s["r"] + (s["r_end"] - s["r"]) * f))
    return out


def outside(U, V, segs):
    """Distance from each point to the nearest gold tube's edge (negative inside it)."""
    best = np.full(U.shape, 9.0)
    P = np.stack([U, V], -1)
    for a, b, r in segs:
        ab = b - a
        L = float(ab @ ab)
        t = np.clip(((P - a) @ ab) / L, 0, 1) if L > 0 else np.zeros(U.shape)
        q = a + t[..., None] * ab
        best = np.minimum(best, np.linalg.norm(P - q, axis=-1) - r)
    return best


def inside(U, V, poly):
    """Which points lie inside a closed outline (even-odd rule)."""
    P = np.array(poly, float)
    res = np.zeros(U.shape, bool)
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        if y0 == y1:
            continue
        cross = ((y0 > V) != (y1 > V)) & (U < x0 + (V - y0) * (x1 - x0) / (y1 - y0))
        res ^= cross
    return res


def cracks(seed):
    """Two hairline cracks running in from the rim, one forking: segments for `outside`."""
    rng = np.random.default_rng(seed * 7 + 3)
    out = []
    for k in range(2):
        a = rng.uniform(0, 2 * math.pi)
        p = np.array([0.5 + math.cos(a) * DISC, 0.5 + math.sin(a) * DISC])
        head = a + math.pi + rng.uniform(-0.5, 0.5)
        for i in range(int(rng.integers(6, 10))):
            head += rng.uniform(-0.6, 0.6)
            q = p + 0.022 * np.array([math.cos(head), math.sin(head)])
            out.append((p, q, 0.0022 * (1 - i / 12)))
            if i == 3 and k == 0:
                b = q + 0.05 * np.array([math.cos(head + 0.9), math.sin(head + 0.9)])
                out.append((q, b, 0.0015))
            p = q
    return out


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- materials
STONE = []


def stone_maps():
    """rock_face_03's photo and displacement (Poly Haven, CC0), fetched once."""
    if not STONE:
        import polyhaven
        diff = polyhaven.photo("rock_face_03")
        disp = polyhaven.photo("rock_face_03", kind="Displacement")
        p = os.path.join(TMP, "icon_stone.png")
        diff.save(p)
        STONE.extend([p, np.asarray(disp.convert("L"), np.float32) / 255])
    return STONE


def stone_mat(photo, glow, seed):
    """The photo, greyed and darkened to the HUD's stone, times the vertex colour (the rim's darkening, the groove's
    dust); the groove's floor (the colour's alpha) adds a faint light in the class's colour."""
    m, nt, out = nodes("stone")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (0.13 * seed, 0.29 * seed, 0)
    mp.inputs["Scale"].default_value = (0.55, 0.55, 0.55)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    tex = image_node(nt, photo)
    nt.links.new(mp.outputs[0], tex.inputs["Vector"])
    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value, hsv.inputs["Value"].default_value = 0.22, 0.11
    nt.links.new(tex.outputs["Color"], hsv.inputs["Color"])
    bc = nt.nodes.new("ShaderNodeBrightContrast")
    bc.inputs["Contrast"].default_value = 0.55
    nt.links.new(hsv.outputs[0], bc.inputs["Color"])
    vc = nt.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "m"
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"
    mul.inputs[0].default_value = 1.0
    nt.links.new(bc.outputs[0], mul.inputs[6])
    nt.links.new(vc.outputs["Color"], mul.inputs[7])
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.82
    nt.links.new(mul.outputs[2], bs.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.6
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(tex.outputs["Color"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], bs.inputs["Normal"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*lin(glow), 1)
    lp = nt.nodes.new("ShaderNodeLightPath")
    nt.links.new(math_node(nt, "MULTIPLY", math_node(nt, "MULTIPLY", vc.outputs["Alpha"], 0.4), lp.outputs["Is Camera Ray"]),
                 em.inputs["Strength"])
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(bs.outputs[0], add.inputs[0])
    nt.links.new(em.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def gold_mat():
    """Worn gold: bright where it stands proud, dark patina where it meets the stone, scuffed by noise."""
    m, nt, out = nodes("gold")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 60.0
    nz.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.035
    wear = math_node(nt, "MULTIPLY", ao.outputs["AO"], math_node(nt, "ADD", math_node(nt, "MULTIPLY", nz.outputs["Fac"], 0.8), 0.6), clamp=True)
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.45, 0.92
    ramp.color_ramp.elements[0].color = (*lin((0.17, 0.14, 0.08)), 1)
    ramp.color_ramp.elements[1].color = (*lin((0.76, 0.63, 0.40)), 1)
    nt.links.new(wear, ramp.inputs[0])
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Metallic"].default_value = 1.0
    nt.links.new(ramp.outputs[0], bs.inputs["Base Color"])
    dent = nt.nodes.new("ShaderNodeTexNoise")          # dents and scratches: the inlay knocked about
    dent.inputs["Scale"].default_value = 150.0
    dent.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], dent.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.3
    bump.inputs["Distance"].default_value = 0.002
    nt.links.new(dent.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs[0], bs.inputs["Normal"])
    nt.links.new(math_node(nt, "ADD", math_node(nt, "MULTIPLY", nz.outputs["Fac"], 0.35), 0.36), bs.inputs["Roughness"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- the scene
def icon_scene(px, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    render_device.use(sc)
    sc.cycles.samples = render_device.samples(samples)
    sc.cycles.use_denoising = True
    sc.render.film_transparent = True
    sc.render.resolution_x = sc.render.resolution_y = px
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*lin((0.56, 0.55, 0.53)), 1)
    bg.inputs["Strength"].default_value = 0.75
    sc.world = world
    cd = bpy.data.cameras.new("cam")
    cd.type = "ORTHO"
    cd.ortho_scale = 1.0
    co = bpy.data.objects.new("cam", cd)
    co.location = (0, 0, 10)
    sc.collection.objects.link(co)
    sc.camera = co
    sd = bpy.data.lights.new("sun", "SUN")      # one sun from the upper left, as the HUD's carving is lit
    sd.energy = 3.2
    sd.angle = math.radians(4.0)
    so = bpy.data.objects.new("sun", sd)
    d = Vector((0.62, -0.62, -0.48)).normalized()
    so.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(so)
    return sc


def stone_disc(strokes, glow, seed):
    photo, disp = stone_maps()
    xs = np.linspace(-DISC - 0.01, DISC + 0.01, N)
    X, Y = np.meshgrid(xs, xs)
    U, V = X + 0.5, 0.5 - Y
    rad = np.hypot(X, Y)
    h, w = disp.shape
    iy = ((V * 0.55 * 0.5 + 0.29 * seed) % 1.0 * (h - 1)).astype(int)    # the same patch of the photo the colour uses
    ix = ((U * 0.55 * 0.5 + 0.13 * seed) % 1.0 * (w - 1)).astype(int)
    def at(k, sc, ox, oy):   # the displacement photo at another scale and patch (k: a smooth noise field, 0-1)
        jy = ((V * sc + oy + 0.29 * seed) % 1.0 * (h - 1)).astype(int)
        jx = ((U * sc + ox + 0.13 * seed) % 1.0 * (w - 1)).astype(int)
        return disp[jy, jx] - 0.5 * k
    pits = at(1, 1.6, 0.41, 0.17)
    stain = np.clip(0.78 + 1.1 * at(1, 0.09, 0.7, 0.3), 0.45, 1.15)
    ragged = at(1, 0.9, 0.23, 0.61)
    relief = (disp[iy, ix] - 0.5) * 0.020 + pits * 0.007
    s = outside(U, V, segments(strokes)) + ragged * 0.016
    groove = DEPTH * (1 - smooth(GAP, GAP + WALL, s))
    pit = np.zeros(U.shape, bool)
    for st in strokes:
        if st.get("hollow"):
            pit |= inside(U, V, st["pts"])
    pit &= s > 0
    groove = np.where(pit, DEPTH * (1.0 + 0.6 * smooth(GAP, GAP + WALL, s)), groove)
    c = outside(U, V, cracks(seed))
    crack = 0.008 * (1 - smooth(0.0, 0.006, c))
    edge = smooth(RIM, DISC + 0.004, rad - at(1, 2.2, 0.5, 0.9) * 0.03)
    z = (relief - crack) * (1 - edge) - groove - 0.05 * edge ** 1.6
    floor = np.where(pit, 1.0, 1 - smooth(GAP * 0.3, GAP + WALL * 0.3, s))
    grime = 1 - smooth(GAP, GAP + WALL + 0.03, s)
    shade = (1 - 0.55 * edge) * (1 - 0.5 * floor) * (1 - 0.28 * grime) * (1 - 0.5 * (1 - smooth(0.0, 0.006, c))) * stain
    col = np.stack([shade, shade, shade, floor * (1 - edge)], -1)
    keep = rad <= DISC + 0.006
    nx = N
    idx = np.arange(nx * nx).reshape(nx, nx)
    quad = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], -1)
    ok = keep.ravel()[quad].any(1)
    verts = np.stack([X.ravel(), Y.ravel(), z.ravel()], -1)
    me = bpy.data.meshes.new("disc")
    me.from_pydata(verts.tolist(), [], quad[ok].tolist())
    ca = me.color_attributes.new("m", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", col.reshape(-1, 4).astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = link(bpy.data.objects.new("disc", me))
    # the disc's outline: a hard circle of alpha (faces outside it are dropped by the render's alpha below)
    me.materials.append(stone_mat(photo, glow, seed))
    return ob


def gold(strokes, mat):
    for s in strokes:
        pts = [(u - 0.5, 0.5 - v) for u, v in s["pts"]]
        if len(pts) == 1:
            me = bpy.data.meshes.new("dot")
            ob = link(bpy.data.objects.new("dot", me))
            import bmesh
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=s["r"])
            bm.to_mesh(me)
            bm.free()
            ob.location = (pts[0][0], pts[0][1], -s["r"] * 0.5)
            ob.scale = (1, 1, FLAT)
            me.materials.append(mat)
            for p in me.polygons:
                p.use_smooth = True
            continue
        dense = [pts[0]]                 # points every ~0.012, so even a straight stroke's weight can wander
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + ([pts[0]] if s["closed"] else [])):
            n = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.012))
            dense += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(1, n + 1)]
        pts = dense[:-1] if s["closed"] else dense
        cu = bpy.data.curves.new("g", "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth = 1.0
        cu.bevel_resolution = 4
        cu.use_fill_caps = True
        sp = cu.splines.new("POLY")
        sp.points.add(len(pts) - 1)
        sp.use_cyclic_u = s["closed"]
        ph = (len(pts) * 0.37 + pts[0][0] * 11.0) % TAU
        for i, (x, y) in enumerate(pts):
            f = i / max(1, len(pts) - 1)
            r = (s["r"] + (s["r_end"] - s["r"]) * f) * (1 + 0.12 * math.sin(f * 7.3 + ph) + 0.06 * math.sin(f * 19.0 + 2 * ph))
            sp.points[i].co = (x, y, -r * 0.5 / FLAT, 1)
            sp.points[i].radius = r
        cu.materials.append(mat)
        link(bpy.data.objects.new("g", cu)).scale = (1, 1, FLAT)
        if not s["closed"]:       # round ends
            for i in (0, -1):
                r = s["r"] if i == 0 else s["r_end"]
                gold([{"pts": [s["pts"][i]], "r": r, "r_end": r, "closed": False}], mat)


def disc_alpha(a, px):
    """Cut the render to the disc with a soft edge (the camera sees the grid's corners round it too)."""
    c = (np.arange(px) + 0.5) / px - 0.5
    X, Y = np.meshgrid(c, c)
    m = 1 - smooth(DISC - 1.2 / px, DISC + 0.6 / px, np.hypot(X, Y))
    a[..., 3] *= m
    return a


def render_icon(iid, px, samples, seed):
    rune, glow = ICONS[iid]
    strokes = rune()
    sc = icon_scene(px, samples)
    stone_disc(strokes, glow, seed)
    gold(strokes, gold_mat())
    sc.render.filepath = os.path.join(TMP, iid + ".png")
    bpy.ops.render.render(write_still=True)
    a = np.asarray(Image.open(sc.render.filepath).convert("RGBA"), np.float32) / 255
    a = disc_alpha(a, px)
    path = os.path.join(OUT, "icon_%s.png" % iid)
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(path)
    return path


def sheet(paths, out):
    """Each icon as hud.gd draws it: in the big ring (150) and a small one (104), on the HUD's dark ground."""
    ring = Image.open(os.path.join(OUT, "skill_ring.png")).convert("RGBA")
    cols = 3
    cw, ch = 290, 180
    rows = (len(paths) + cols - 1) // cols
    im = Image.new("RGBA", (cols * cw, rows * ch), (24, 23, 26, 255))
    for k, p in enumerate(paths):
        ic = Image.open(p).convert("RGBA")
        x0, y0 = (k % cols) * cw + 10, (k // cols) * ch + 14
        for sz, dx in ((150, 0), (104, 165)):
            r = ring.resize((sz, sz), Image.LANCZOS)
            im.alpha_composite(r, (x0 + dx, y0 + (150 - sz) // 2))
            isz = int(round(sz * 0.74))
            im.alpha_composite(ic.resize((isz, isz), Image.LANCZOS), (x0 + dx + int(sz * 0.13), y0 + (150 - sz) // 2 + int(sz * 0.13)))
    im.save(out)
    print("sheet:", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--px", type=int, default=PX)
    ap.add_argument("--sheet")
    a = ap.parse_args()
    ids = a.only or list(ICONS)
    paths = []
    t0 = time.time()
    for k, iid in enumerate(ids):
        t = time.time()
        paths.append(render_icon(iid, a.px, a.samples, list(ICONS).index(iid) + 1))
        print("%s %.1fs" % (iid, time.time() - t), flush=True)
    print("all %.0fs" % (time.time() - t0))
    if a.sheet:
        sheet(paths, a.sheet)


if __name__ == "__main__":
    main()
