#!/usr/bin/env python3
"""Gear and hero concepts (owner request, 2026-12-23): each choice as a ladder of five, from minimal to extreme, on the
same figure under the game's sun, with the same figure at the game's size below it (GEAR.md). Concepts only.

    python3 tools/gear_concepts.py render shape finish     # figures whose names start so (several may run side by side)
    python3 tools/gear_concepts.py sheets                  # lays out tools/mockups/gear_*.jpg from what is rendered
    RENDER_DRAFT=1 ...                                     # half size, 16 samples, no small figures

Renders go to tools/.cache/gear_out. The body is MakeHuman's (CC0, gear_body.py), the materials Poly Haven's (CC0).
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, ".cache", "gear_out")
BIG = (880, 1280, 2.62)                # px wide, px high, metres high
GAME = (600, 600, 600 / (88 * 3 / (1.83 * math.cos(math.asin(64 / 96)))))      # the game's camera at 3x: shown at 1.5x, a 1080p phone
BUST = (800, 800, 0.60)
CLOSE = (1060, 1325, 1.36)            # the picks, from the knee up

FIG = {}


def fig(name, body=None, glow=False, bust=False, **look):
    def go(fn):
        FIG[name] = {"fn": fn, "body": body or {}, "glow": glow, "bust": bust, "look": look}
        return fn
    return go


# ------------------------------------------------------------------ colours and cloth used throughout (STYLE.md: faded)

LINEN, WOOL, SLATE, MADDER = (0.60, 0.54, 0.43), (0.36, 0.30, 0.24), (0.27, 0.28, 0.30), (0.45, 0.19, 0.15)
SOOT, ASH, SALT, SEA = (0.19, 0.17, 0.165), (0.40, 0.38, 0.36), (0.68, 0.68, 0.62), (0.28, 0.38, 0.35)
BROWN, TAR, TAN = (0.33, 0.21, 0.14), (0.17, 0.13, 0.11), (0.46, 0.32, 0.20)
IRON, STEEL, BRONZE, GOLD, BRASS = (0.40, 0.39, 0.38), (0.58, 0.58, 0.58), (0.52, 0.37, 0.20), (0.80, 0.57, 0.22), (0.58, 0.45, 0.22)
BONE = (0.70, 0.64, 0.52)
EMBER, BRINE = (1.0, 0.42, 0.10), (0.35, 0.95, 0.78)
DARK, FAIR, GREY, RED = (0.13, 0.095, 0.075), (0.46, 0.34, 0.2), (0.55, 0.54, 0.52), (0.32, 0.14, 0.075)

MAN = dict(sex=1.0, muscle=0.74, weight=0.45, age=0.12, face={"head/head-square": 0.4, "chin/chin-width-incr": 0.3, "nose/nose-hump-incr": 0.3})
WOMAN = dict(sex=0.0, muscle=0.62, weight=0.42, age=0.05, height=1.74, face={"head/head-oval": 0.3})
ELDER = dict(sex=1.0, muscle=0.5, weight=0.42, age=0.62, height=1.80, face={"nose/nose-hump-incr": 0.6, "cheek/*-cheek-bones-incr": 0.5, "head/head-rectangular": 0.4})


def face(f, hair="swept", col=DARK, beard=None):
    if hair:
        f.hair(hair, col)
    f.brows(tuple(c * 0.85 for c in col))
    f.lashes((0.07, 0.05, 0.04))
    if beard:
        f.beard(beard, col)


# ------------------------------------------------------------------ the three classes at five strengths

def sellsword(f, lv, helm=True, glow=True):
    from gear_kit import cloth, leather, metal, plain
    face(f, "swept" if lv < 3 or not helm else None, DARK, "short")
    if lv == 1:
        f.shirt(cloth(LINEN, wear=0.8))
        f.trousers(cloth(SLATE, asset="caban"))
        f.boots(leather(BROWN))
        f.belt(leather(TAR), buckle=metal(IRON), end=0.16)
        f.sword(metal(IRON, rust=0.7), L=0.56, w=0.045, guard=0.12, hand=0.15, pommel=0.016)
        return
    if lv == 2:
        f.shirt(cloth(MADDER, wear=0.8), sleeve=1.93, bag=0.008)
        f.trousers(cloth(SLATE, asset="caban"))
        f.boots(leather(BROWN), top=1.3)
        j = leather(BROWN)
        f.breastplate(j, trim=leather(TAR), off=0.022, bottom=1.0, ridge=0.004, neck=1.5, wide=0.17)
        f.tubecloth(j, f.z("waist") - 0.04, 0.80, -165, 165, ease=0.026, flare=0.05, folds=5, amp=0.006, rows=12, trim=leather(TAR), grow=0.0)
        for s in "lr":
            f.plate("arm" + s, 1.2, 1.9, leather(TAR), off=0.017, ridge=0.0, trim=leather(BROWN), trim_r=0.003)
            f.pauldron(j, s, size=0.72, lames=1, trim=leather(TAR), ridge=0.0)
        f.belt(leather(TAR), buckle=metal(BRONZE), end=0.2)
        f.pouch(52, leather(TAN))
        f.sword(metal(STEEL, rust=0.25), L=0.72, w=0.052, guard=0.17, hilt=metal(BRONZE, rust=0.1))
        return
    iron = metal(IRON, rust=0.35) if lv == 3 else metal((0.34, 0.33, 0.33), rust=0.15)
    tr = metal(BRONZE, rust=0.15, rough=0.4) if lv < 5 else metal(GOLD, rust=0, rough=0.34, grit=0.6)
    red = cloth(MADDER if lv == 3 else (0.50, 0.13, 0.11), asset="caban", wear=0.7 if lv < 5 else 0.35)
    if lv == 5:
        iron = metal((0.27, 0.27, 0.29), rust=0, pat="scroll", size=0.21, inlay=GOLD, grit=0.7)
    f.shirt(metal(IRON, pat="mail", size=0.062, rust=0.1), hem=0.9, sleeve=1.25, ease=0.018)
    f.trousers(cloth(SLATE, asset="caban"))
    f.boots(leather(TAR), top=1.3)
    f.gloves(leather(TAR))
    f.breastplate(iron, tr)
    f.tubecloth(red, f.z("belt"), 0.62 if lv == 3 else 0.5, -172, 172, ease=0.03, flare=0.09, folds=7, amp=0.012, rows=18, trim=tr if lv > 3 else None, trim_r=0.004)
    f.gorget(iron, tr)
    f.pauldron(iron, trim=tr, size={3: 1.0, 4: 1.55, 5: 2.25}[lv], lames={3: 2, 4: 3, 5: 3}[lv], tiers={3: 1, 4: 1, 5: 2}[lv], spikes={3: 0, 4: 0, 5: 3}[lv],
               flange={3: 0, 4: 0.05, 5: 0.07}[lv], lift={3: 0, 4: 0.15, 5: 0.4}[lv], spike_mat=plain(BONE, rough=0.5) if lv == 5 else None, trim_r={3: 0.004, 4: 0.006, 5: 0.008}[lv])
    f.tassets(iron, tr, long={3: 0.17, 4: 0.24, 5: 0.32}[lv], rows={3: 1, 4: 2, 5: 3}[lv], at=(-46, 46) if lv == 3 else (-92, -42, 42, 92), ease=0.045)
    f.belt(leather(TAR), buckle=tr, h=0.05 if lv < 5 else 0.08)
    for s in "lr":
        f.plate("arm" + s, 1.15, 1.95, iron, trim=tr, flare={3: 0.0, 4: 0.022, 5: 0.05}[lv])
        f.plate("leg" + s, 1.08, 1.9, off=0.027, mat=iron, trim=tr, flare={3: 0.0, 4: 0.012, 5: 0.035}[lv], ridge=0.016)
    if helm:
        if lv == 3:
            f.helm(iron, tr, nasal=True, cheeks=0.07, neck=0.03)
        elif lv == 4:
            f.helm(iron, tr, cheeks=0.11, nasal=True, neck=0.05, crest="wings", crest_mat=metal(STEEL, rust=0.05), ridge=0.08)
        else:
            f.helm(iron, tr, mask=True, cheeks=0.0, neck=0.06, crest="great horns", crest_mat=plain((0.16, 0.13, 0.12), rough=0.45), ridge=0.1, point=0.03)
    if lv == 5:
        f.fur((0.22, 0.17, 0.14), L=0.10, n=6500, width=0.11, ease=0.06, a=(70, 290))
    if lv >= 3:
        f.cape(red, z1={3: 0.5, 4: 0.22, 5: 0.06}[lv], spread={3: 66, 4: 82, 5: 100}[lv], flare={3: 0.12, 4: 0.2, 5: 0.36}[lv], trim=tr if lv > 3 else None, folds=6 if lv < 5 else 9)
    if lv == 3:
        f.sword(metal(STEEL, rust=0.1), L=0.82, w=0.056, guard=0.2, hilt=tr)
    elif lv == 4:
        f.sword(metal(STEEL, rust=0.0), L=1.05, w=0.075, guard=0.27, hilt=tr, hand=0.27, pommel=0.026, fuller=plain(EMBER, emit=1.6, noise=0) if glow else metal(BRONZE, rust=0))
    else:
        f.sword(metal((0.30, 0.30, 0.33), rust=0, pat="scroll", size=0.16, inlay=GOLD), L=1.32, w=0.19, kind="cleaver", guard=0.36, hilt=tr, hand=0.36, pommel=0.036, t=0.022,
                edge=plain(EMBER, emit=5, noise=0) if glow else None, fuller=plain(EMBER, emit=5, noise=0) if glow else None, tilt=(-0.16, 0, 0))
        if glow:
            f.motes(f.b.palm["r"]["at"] + [-0.15, 0, 0.7], (0.12, 0.1, 0.4), 60, plain(EMBER, emit=8, noise=0))


def ashcaller(f, lv, glow=True):
    from gear_kit import U, ball, cloth, hair_mat, horn, leather, metal, plain, tube, spline
    import numpy as np
    face(f, "tail" if lv in (1,) else None, RED)
    ember = plain(EMBER, emit={3: 5, 4: 7, 5: 9}.get(lv, 4), noise=0)
    if lv == 1:
        w = cloth(ASH, wear=0.9)
        f.shirt(w, bag=0.012)
        f.tubecloth(w, f.z("belt"), 0.42, ease=0.018, flare=0.08, folds=6)
        f.trousers(cloth(SOOT))
        f.boots(leather(TAR))
        f.belt(cloth(SOOT), h=0.06, soft=0.004)
        f.mantle(cloth(SOOT, asset="caban"), z1=1.34)
        f.staff(plain((0.26, 0.19, 0.13), rough=0.9), up=0.35, down=1.12, r=0.013)
        return
    robe = cloth({2: SOOT, 3: SOOT, 4: (0.16, 0.12, 0.125), 5: (0.14, 0.09, 0.10)}[lv], wear=0.7 if lv < 4 else 0.45)
    rust = cloth({2: (0.42, 0.2, 0.13), 3: (0.44, 0.2, 0.12), 4: (0.52, 0.17, 0.08), 5: (0.58, 0.15, 0.06)}[lv], asset="caban", wear=0.6)
    tr = metal(BRASS, rust=0.12, rough=0.4) if lv < 5 else metal(GOLD, rust=0, rough=0.33, grit=0.5)
    f.boots(leather(TAR))
    f.shirt(robe, sleeve=1.8, bag=0.012)
    f.tubecloth(robe if lv > 2 else robe, f.z("belt") + 0.02, 0.10, ease=0.02, flare={2: 0.13, 3: 0.12, 4: 0.17, 5: 0.24}[lv], folds=9, amp=0.02, trim=tr if lv > 3 else None, trim_r=0.005)
    f.bell(robe, r={2: 0.10, 3: 0.12, 4: 0.16, 5: 0.2}[lv], trim=tr if lv > 2 else None, droop={2: 0.05, 3: 0.09, 4: 0.13, 5: 0.17}[lv])
    f.belt(rust, h=0.11, soft=0.005)
    f.tubecloth(rust, f.z("belt") - 0.02, 0.42 if lv < 4 else 0.24, -15, 15, ease=0.05, flare=0.12, folds=3, amp=0.006, rows=20, cols=14, trim=tr if lv > 2 else None)
    if lv >= 3:
        co = cloth((0.24, 0.20, 0.19) if lv == 3 else (0.2, 0.13, 0.12), asset="caban", wear=0.6, **({"pat": "scroll", "size": 0.24, "inlay": GOLD} if lv == 5 else {}))
        f.tubecloth(co, f.z("belt") + 0.06, 0.2, 38, 322, ease=0.05, flare={3: 0.17, 4: 0.24, 5: 0.36}[lv], folds=7, amp=0.02, trim=tr, trim_r=0.006)
        f.belt(leather(TAR), h=0.035, buckle=tr, end=0.18)
        f.pouch(-55, leather(BROWN))
        f.pouch(58, leather(TAR), w=0.04)
    if lv > 2:                      # the mantle's clasp
        q = f.sup(1.43, 0, ease=0.05)
        ball(q, 0.02 if lv < 5 else 0.03, tr, squash=(1, 0.4, 1), seg=16)
        ball(q + [0, -0.007, 0], 0.011 if lv < 5 else 0.018, ember if glow and lv > 3 else plain((0.4, 0.08, 0.04), rough=0.1, coat=1.0), squash=(1, 0.6, 1), seg=12)
    if lv in (2, 3):
        f.hood(robe if lv == 2 else cloth((0.24, 0.20, 0.19), asset="caban"), trim=tr if lv == 3 else None, peak=0.045)
    if lv == 4:
        f.mantle(cloth((0.2, 0.13, 0.12), asset="caban"), z1=1.30, trim=tr, flare=0.06)
        f.hood(robe, trim=tr, peak=0.09, mantle=False, deep=0.06)
        f.pauldron(metal((0.3, 0.24, 0.2), rust=0.1, pat="band", size=0.3, inlay=BRASS), size=1.35, lames=1, trim=tr, flange=0.10, lift=0.3, trim_r=0.006)
    if lv == 5:
        f.hair("wild", RED)
        f.mantle(rust, z1=1.28, trim=tr, flare=0.08)
        f.pauldron(metal((0.24, 0.18, 0.17), rust=0, pat="scroll", size=0.21, inlay=EMBER, glow=((1.0, 0.18, 0.02, 1), 3.0)), size=1.9, lames=1, tiers=2, trim=tr, flange=0.16, lift=0.55, trim_r=0.008,
                   spikes=2, spike_mat=plain((0.12, 0.09, 0.085), rough=0.5))
        c, r = f.skull()
        for i in range(9):
            a = math.radians(-100 + 25 * i)
            b = c + np.array([math.sin(a) * (r[0] + 0.012), -math.cos(a) * (r[1] + 0.012), 0.035])
            o = np.array([math.sin(a), -math.cos(a), 0])
            L = 0.17 + 0.12 * math.cos(a) ** 2
            horn([b, b + o * 0.045 + U * L * 0.4, b + o * 0.03 + U * L], 0.013, plain((0.12, 0.09, 0.085), rough=0.5), rings=False)
        tube([c + np.array([math.sin(a) * (r[0] + 0.012), -math.cos(a) * (r[1] + 0.012), 0.03]) for a in np.linspace(0, 6.28, 40)[:-1]], 0.009, tr, closed=True)
        f.wings((1.0, 0.34, 0.06), 2.6, span=0.95)
        f.motes((0, 0, 1.1), (0.45, 0.35, 0.6), 110, ember)
    wood = plain((0.17, 0.12, 0.09), rough=0.85)
    top, d = f.staff(wood, up={2: 0.55, 3: 0.62, 4: 0.72, 5: 0.80}[lv], down=1.14, bind=leather(TAN) if lv < 4 else tr, r=0.014)
    if lv == 2:
        ball(top + d * 0.02, 0.03, metal(BRONZE), seg=14)
    else:
        n, k = {3: 4, 4: 5, 5: 7}[lv], {3: 1.0, 4: 1.35, 5: 2.0}[lv]
        for i in range(n):          # a brazier of iron claws round a coal
            a = 2 * math.pi * i / n
            o = np.array([math.cos(a), math.sin(a), 0])
            horn([top - d * 0.03, top + d * 0.02 * k + o * 0.05 * k, top + d * 0.09 * k + o * 0.055 * k, top + d * 0.17 * k + o * 0.018 * k], 0.010 * k ** 0.7, tr if lv > 3 else metal(IRON), rings=False)
        ball(top + d * 0.06 * k, 0.026 * k, ember if glow else plain((0.2, 0.08, 0.05)), seg=14)
        if lv > 3 and glow:
            f.flames([top + d * 0.06 * k + np.array([x, 0, 0]) for x in np.linspace(-0.02 * k, 0.02 * k, 9)], 0.15 * k, (1.0, 0.36, 0.06), 6, n=700 if lv == 4 else 1500, r=0.004)


def saltbinder(f, lv, glow=True):
    from gear_kit import U, ball, cloth, horn, leather, metal, plain, tube, spline
    import numpy as np
    face(f, "long" if lv != 5 else "long", GREY, "short" if lv < 3 else "long")
    bone, shell = plain(BONE, rough=0.55), plain((0.66, 0.60, 0.55), rough=0.3, coat=0.4)
    salt = plain((0.82, 0.84, 0.80), rough=0.25, coat=0.5)
    brine = plain(BRINE, emit={3: 3, 4: 5, 5: 7}.get(lv, 2), noise=0)
    if lv == 1:
        f.shirt(cloth(SALT, wear=0.9), bag=0.01)
        f.trousers(cloth(SEA, wear=0.8))
        f.boots(leather(TAR))
        f.breastplate(leather((0.36, 0.30, 0.2), wear=0.9), off=0.036, bottom=1.0, ridge=0.0, wide=0.15)
        f.tubecloth(leather((0.36, 0.30, 0.2), wear=0.9), f.z("belt"), 0.55, -80, 80, ease=0.034, flare=0.05, folds=4, amp=0.008, rows=16, cols=50)
        f.belt(cloth((0.42, 0.36, 0.25)), h=0.03)
        f.staff(plain((0.45, 0.41, 0.35), rough=0.9), up=0.3, down=1.12, r=0.012)
        return
    white = cloth({2: SALT, 3: SALT, 4: (0.74, 0.75, 0.70), 5: (0.80, 0.82, 0.78)}[lv], wear=0.75 if lv < 4 else 0.4)
    sea = cloth({2: SEA, 3: SEA, 4: (0.16, 0.36, 0.34), 5: (0.08, 0.40, 0.38)}[lv], asset="caban", wear=0.6)
    tr = {2: cloth(SEA), 3: metal(BRONZE, rust=0.3), 4: metal((0.62, 0.62, 0.56), rust=0.0), 5: metal((0.82, 0.80, 0.70), rust=0, rough=0.3, grit=0.4)}[lv]
    f.boots(leather(TAR))
    f.shirt(white, sleeve=1.8, bag=0.012)
    f.tubecloth(white, f.z("belt") + 0.02, 0.12, ease=0.02, flare={2: 0.10, 3: 0.11, 4: 0.17, 5: 0.26}[lv], folds=8, amp=0.018, trim=None if lv < 4 else tr)
    f.bell(white, r={2: 0.10, 3: 0.11, 4: 0.15, 5: 0.2}[lv], droop={2: 0.05, 3: 0.08, 4: 0.13, 5: 0.18}[lv], trim=tr if lv > 3 else None)
    f.lapels(sea, w=0.06, ease=0.032)
    f.belt(sea, h=0.10, soft=0.005)
    f.tubecloth(sea, f.z("belt") - 0.02, 0.5 if lv < 4 else 0.26, -13, 13, ease=0.05, flare=0.10, folds=3, amp=0.006, rows=18, cols=12, trim=tr if lv > 2 else None)
    if lv >= 3:
        f.breastplate(metal((0.42, 0.47, 0.44) if lv == 3 else (0.45, 0.56, 0.52), pat="scale", size=0.17, rust=0.12 if lv == 3 else 0, rough=0.38), trim=tr, off=0.034, bottom=1.12, ridge=0.0, wide=0.14)
        f.tubecloth(sea, f.z("belt") + 0.04, 0.45 if lv == 3 else 0.2, 50, 310, ease=0.05, flare={3: 0.14, 4: 0.22, 5: 0.36}[lv], folds=6, amp=0.018, trim=tr)
        f.belt(leather((0.4, 0.33, 0.24)), h=0.03)
        f.charms({3: (-62, -40, 34, 70), 4: (-80, -58, -34, 32, 55, 82), 5: (-95, -75, -52, -30, 30, 50, 74, 98)}[lv], [bone, shell, salt], r=0.014 if lv < 5 else 0.018, L=0.17 if lv < 5 else 0.26)
    if lv == 3:
        f.mantle(cloth((0.34, 0.36, 0.33), asset="caban"), z1=1.31, trim=leather((0.5, 0.42, 0.3)), flare=0.05, over=True)
        f.charms((-60, -35, -12, 12, 35, 60), [bone, shell], z=1.33, L=0.05, r=0.011, seed=4)
    if lv in (4, 5):
        f.mantle(sea, z1=1.28, trim=tr, flare=0.07, over=True)
        f.pauldron(plain((0.62, 0.60, 0.55), rough=0.32, coat=0.3) if lv == 4 else plain((0.70, 0.74, 0.70), rough=0.25, coat=0.6), size=1.35 if lv == 4 else 2.0, lames=0, tiers=1 if lv == 4 else 2, trim=tr, ribs=14, ridge=0,
                   edge=lambda ph: 1 + 0.05 * abs(math.cos(ph * 7)), lift=0.2 if lv == 4 else 0.45, trim_r=0.005)
    if lv >= 3:
        c, r = f.skull()
        n = {3: 0, 4: 7, 5: 11}[lv]
        tube([c + np.array([math.sin(a) * (r[0] + 0.014), -math.cos(a) * (r[1] + 0.014), 0.035]) for a in np.linspace(0, 6.28, 40)[:-1]], 0.006, leather((0.4, 0.33, 0.24)) if lv == 3 else tr, closed=True)
        for i in range(n):
            a = math.radians(-80 + 160 * i / (n - 1))
            b = c + np.array([math.sin(a) * (r[0] + 0.014), -math.cos(a) * (r[1] + 0.014), 0.04])
            o = np.array([math.sin(a), -math.cos(a), 0])
            L = (0.09 if lv == 4 else 0.20) * (0.55 + 0.45 * math.cos(a * 1.1))
            horn([b, b + o * 0.02 + U * L * 0.5, b + o * (0.03 + 0.02 * (i % 2)) + U * L], 0.009 if lv == 4 else 0.012, plain((0.72, 0.70, 0.64), rough=0.4, coat=0.3), rings=False)
            if lv == 5 and i % 2 == 0:
                horn([b + U * L * 0.4 + o * 0.015, b + U * L * 0.62 + o * 0.05 + np.array([0.03 * (1 if i > 5 else -1), 0, 0])], 0.007, plain((0.72, 0.70, 0.64), rough=0.4, coat=0.3), rings=False, n=8)
        if lv == 3:
            ball(c + [0, -r[1] - 0.02, 0.035], 0.016, shell, squash=(1, 0.5, 1.1), seg=14)
    wood = plain((0.50, 0.46, 0.39), rough=0.85)
    top, d = f.staff(wood, up={2: 0.5, 3: 0.6, 4: 0.7, 5: 0.78}[lv], down=1.14, r=0.013, bind=leather((0.4, 0.33, 0.24)))
    side = unit_x(f)
    if lv == 2:
        horn([top - d * 0.02, top + d * 0.05 + side * 0.04, top + d * 0.10 + side * 0.015], 0.012, wood, rings=False)
    else:           # a crook of bone with a lamp of salt in it
        k = {3: 1.0, 4: 1.4, 5: 2.1}[lv]
        P = [top - d * 0.05, top + d * 0.10 * k - side * 0.05 * k, top + d * 0.20 * k + side * 0.02 * k, top + d * 0.15 * k + side * 0.10 * k, top + d * 0.07 * k + side * 0.085 * k]
        horn(P, 0.016 * k ** 0.6, bone, n=36, tip=0.35)
        q = top + d * 0.085 * k + side * 0.02 * k
        ball(q, 0.026 * k, brine if glow else salt, squash=(1, 1, 1.35), seg=12)
        tube([q + d * 0.03 * k, top + d * 0.195 * k + side * 0.02 * k], 0.003, leather(TAR))
        if lv > 3:
            f.charms_at(P[3], [bone, shell, salt], 0.14 * k)
    if lv == 5 and glow:
        f.wings((0.22, 0.80, 0.66), 1.9, span=0.95)
        f.motes((0, 0, 1.0), (0.45, 0.35, 0.55), 100, brine)


def unit_x(f):
    import numpy as np
    return np.array([1.0, 0, 0])


for _c, _fn, _b in (("sellsword", sellsword, MAN), ("ashcaller", ashcaller, WOMAN), ("saltbinder", saltbinder, ELDER)):
    for _l in range(1, 6):
        FIG["way%d_%s" % (_l, _c)] = {"fn": (lambda f, fn=_fn, l=_l: fn(f, l)), "body": _b, "glow": _l >= 3, "bust": False}


# ------------------------------------------------------------------ 1 shape: iron and leather only, no light, no gold (1-3: way1-3_sellsword)

@fig("shape4", MAN)
def _(f):
    sellsword(f, 4, glow=False)


@fig("shape5", MAN)
def _(f):
    from gear_kit import cloth, leather, metal, plain
    iron, tr, red = metal((0.34, 0.33, 0.33), rust=0.15), metal(BRONZE, rust=0.15, rough=0.4), cloth(MADDER, asset="caban", wear=0.7)
    f.shirt(metal(IRON, pat="mail", size=0.062, rust=0.1), hem=0.9, sleeve=1.25, ease=0.018)
    f.trousers(cloth(SLATE, asset="caban"))
    f.boots(leather(TAR), top=1.3)
    f.gloves(leather(TAR))
    f.breastplate(iron, tr, off=0.035)
    f.tubecloth(red, f.z("belt"), 0.42, -172, 172, ease=0.03, flare=0.13, folds=7, amp=0.012, rows=18)
    f.pauldron(iron, trim=tr, size=2.5, lames=3, tiers=3, spikes=3, flange=0.08, lift=0.4, spike_mat=plain(BONE, rough=0.5), trim_r=0.008)
    f.tassets(iron, tr, long=0.34, rows=3, at=(-92, -42, 42, 92), ease=0.05)
    f.belt(leather(TAR), buckle=tr, h=0.08)
    for s in "lr":
        f.plate("arm" + s, 1.1, 1.95, iron, trim=tr, flare=0.06, off=0.022)
        f.plate("leg" + s, 1.02, 1.9, iron, trim=tr, flare=0.045, ridge=0.02, off=0.022)
    f.helm(iron, tr, mask=True, neck=0.06, crest="great horns", crest_mat=plain((0.16, 0.13, 0.12), rough=0.45), ridge=0.1, point=0.03)
    f.fur((0.24, 0.19, 0.15), L=0.12, n=7000, width=0.12, ease=0.07, a=(65, 295))
    f.cape(red, z1=0.05, spread=105, flare=0.42, folds=9)
    f.sword(metal(STEEL, rust=0.15), L=1.4, w=0.22, kind="cleaver", guard=0.38, hilt=tr, hand=0.38, pommel=0.038, t=0.022, tilt=(-0.16, 0, 0))


# ------------------------------------------------------------------ 2 finish: one armour, five smiths

def finish(f, n):
    from gear_kit import ball, cloth, leather, metal, plain
    import numpy as np
    plate = {1: lambda: metal((0.27, 0.25, 0.24), rust=0.8, rough=0.6), 2: lambda: metal(STEEL, rust=0.12), 3: lambda: metal((0.44, 0.44, 0.45), rust=0.05),
             4: lambda: metal((0.30, 0.30, 0.33), rust=0, pat="band", size=0.32, inlay=GOLD, grit=0.8), 5: lambda: metal(GOLD, rust=0, rough=0.3, pat="scroll", size=0.17, inlay=(0.95, 0.74, 0.36), grit=0.45)}[n]()
    low = plate if n != 4 else metal((0.30, 0.30, 0.33), rust=0, grit=0.8)
    tr = {1: None, 2: metal((0.36, 0.36, 0.36), rust=0.1), 3: metal(BRONZE, rust=0.08, rough=0.38), 4: metal(GOLD, rust=0, rough=0.33, grit=0.5), 5: metal((0.90, 0.68, 0.32), rust=0, rough=0.26, grit=0.3)}[n]
    gem = {4: plain((0.45, 0.03, 0.04), rough=0.08, noise=0.1, coat=1.0), 5: plain((0.55, 0.02, 0.05), rough=0.05, noise=0, coat=1.0)}.get(n)
    skirt = cloth({1: WOOL, 2: SLATE, 3: MADDER, 4: (0.42, 0.10, 0.09), 5: (0.46, 0.07, 0.08)}[n], asset="caban", wear={1: 1.0, 2: 0.8, 3: 0.6, 4: 0.4, 5: 0.2}[n], **({"pat": "scroll", "size": 0.2, "inlay": GOLD} if n == 5 else {}))
    r = {1: 0.004, 2: 0.004, 3: 0.006, 4: 0.007, 5: 0.009}[n]
    face(f, None, DARK, "short")
    f.shirt(metal(GOLD if n == 5 else IRON, pat="mail", size=0.062, rust=0.6 if n == 1 else 0.05) if n > 1 else cloth(WOOL, pat="quilt", size=0.32, wear=1.0), hem=0.9, sleeve=1.3, ease=0.018)
    f.trousers(cloth(SLATE, asset="caban"))
    f.boots(leather(TAR), top=1.3)
    f.gloves(leather(TAR))
    f.breastplate(plate, tr, trim_r=r)
    f.tubecloth(skirt, f.z("belt"), 0.6, -172, 172, ease=0.03, flare=0.09, folds=7, amp=0.012, rows=18, trim=tr if n > 3 else None)
    f.gorget(plate, tr)
    f.pauldron(plate, trim=tr, size=1.25, lames=2, trim_r=r, flange=0.03, gem=gem)
    f.tassets(low, tr, long=0.22, rows=2, at=(-88, -42, 42, 88), ease=0.045)
    f.belt(leather(TAR if n < 4 else (0.3, 0.1, 0.08)), buckle=tr or metal(IRON, rust=0.8))
    for s in "lr":
        f.plate("arm" + s, 1.15, 1.95, low, trim=tr, trim_r=r * 0.8, flare=0.012)
        f.plate("leg" + s, 1.08, 1.9, off=0.027, mat=low, trim=tr, trim_r=r * 0.8, ridge=0.016, flare=0.008)
    f.helm(plate, tr, nasal=True, cheeks=0.09, neck=0.04, trim_r=r * 0.8, crest="fin" if n > 2 else None, crest_mat=tr)
    y = f.H["spine_03"][1]
    if gem:
        c, h = f.crown
        ball(c + [0, -h[1] * 1.06 - 0.006, 0.05], 0.013, gem, squash=(1, 0.6, 1.4))
        q = f.sup(1.40, 0, ease=0.062)
        ball(q, 0.024 if n == 4 else 0.032, gem, squash=(1, 0.5, 1.2))
        P = [q + np.array([math.cos(a) * 0.034 * (n / 4), 0.004, math.sin(a) * 0.04 * (n / 4)]) for a in np.linspace(0, 6.28, 24)[:-1]]
        from gear_kit import tube
        tube(P, 0.006, tr, closed=True)
    if n == 5:
        for s in (1, -1):
            f.chain([f.sup(1.47, s * 0.75, ease=0.07), f.sup(1.34, s * 0.35, ease=0.075), f.sup(1.38, 0, ease=0.07)], tr)
            f.chain([f.sup(1.0, s * 1.2, ease=0.09), f.sup(0.9, s * 0.7, ease=0.10), f.sup(0.99, s * 0.15, ease=0.09)], tr)
        for a in range(-60, 61, 20):
            ball(f.sup(f.z("belt"), math.radians(a), ease=0.062), 0.011, gem)
    f.sword(metal(IRON, rust=0.9) if n == 1 else metal(STEEL, rust=0.05), L=0.95, w=0.062, guard=0.23, hilt=tr or metal(IRON, rust=0.9), hand=0.24, fuller=tr if n > 3 else None, gem=gem)


for _n in range(1, 6):
    FIG["finish%d" % _n] = {"fn": (lambda f, n=_n: finish(f, n)), "body": MAN, "glow": False, "bust": False}


# ------------------------------------------------------------------ 3 colour: one outfit, five dye vats

def colour(f, n):
    from gear_kit import cloth, leather, metal
    a, b, c, wear = {1: (LINEN, WOOL, (0.44, 0.38, 0.30), 0.9), 2: ((0.52, 0.46, 0.38), (0.42, 0.24, 0.20), (0.36, 0.31, 0.26), 0.75), 3: ((0.30, 0.28, 0.27), (0.50, 0.12, 0.10), (0.20, 0.17, 0.16), 0.5),
                     4: ((0.09, 0.27, 0.30), (0.62, 0.40, 0.12), (0.05, 0.17, 0.20), 0.35), 5: ((0.10, 0.22, 0.72), (0.90, 0.16, 0.12), (0.98, 0.76, 0.12), 0.05)}[n]
    plate = metal(IRON, rust=0.3) if n < 4 else metal(STEEL, rust=0.0) if n == 4 else metal((0.93, 0.93, 0.95), rust=0, rough=0.3, grit=0.1)
    tr = {1: leather(BROWN), 2: leather(BROWN), 3: metal(BRONZE, rust=0.1), 4: metal(GOLD, rust=0.0, grit=0.5), 5: metal((1.0, 0.78, 0.3), rust=0, rough=0.28, grit=0.1)}[n]
    A, B, C = (cloth(x, asset=s, wear=wear) for x, s in ((a, "rough_linen"), (b, "caban"), (c, "caban")))
    face(f, "swept", DARK, "short")
    f.shirt(A, bag=0.012, sleeve=1.9)
    f.trousers(C)
    f.boots(leather(BROWN if n < 5 else (0.6, 0.12, 0.1)))
    f.tubecloth(A, f.z("belt") + 0.02, 0.5, -170, 170, ease=0.022, flare=0.10, folds=7, amp=0.014, rows=22, trim=tr if n > 2 else None)
    f.breastplate(plate if n > 1 else leather(BROWN), tr, off=0.03, bottom=1.16)
    f.tubecloth(B, f.z("belt"), 0.42, -17, 17, ease=0.045, flare=0.08, folds=3, amp=0.006, rows=20, cols=16, trim=tr if n > 2 else None)
    f.belt(B, h=0.095, soft=0.005)
    f.belt(leather(TAR), h=0.032, buckle=metal(BRONZE, rust=0.1))
    for s in "lr":
        f.plate("arm" + s, 1.2, 1.92, plate if n > 1 else leather(BROWN), trim=tr, trim_r=0.004, off=0.018)
    f.mantle(B, z1=1.37, trim=tr if n > 2 else None, ease=0.045, over=True)
    f.cape(B, z1=0.3, spread=75, ease=0.045, trim=tr if n > 2 else None)
    f.sword(metal(STEEL, rust=0.1), L=0.82, w=0.056, guard=0.2, hilt=metal(BRONZE, rust=0.1))


for _n in range(1, 6):
    FIG["colour%d" % _n] = {"fn": (lambda f, n=_n: colour(f, n)), "body": MAN, "glow": False, "bust": False}


# ------------------------------------------------------------------ 4 light: one dark armour, from no light to wings

def light(f, n):
    from gear_kit import cloth, leather, metal, plain
    import numpy as np
    e = (1.0, 0.40, 0.09)
    dark = metal((0.29, 0.28, 0.29), rust=0.12) if n < 4 else metal((0.26, 0.25, 0.27), rust=0, pat="band" if n == 4 else "scroll", size=0.36 if n == 4 else 0.34, inlay=EMBER, glow=((1.0, 0.16, 0.02, 1), 1.6 if n == 4 else 1.8))
    low = metal((0.27, 0.26, 0.28), rust=0.05)
    tr = metal(BRONZE, rust=0.1)
    face(f, None, DARK, "short")
    f.shirt(metal(IRON, pat="mail", size=0.062, rust=0.1), hem=0.9, sleeve=1.3, ease=0.018)
    f.trousers(cloth(SLATE, asset="caban"))
    f.boots(leather(TAR), top=1.3)
    f.gloves(leather(TAR))
    f.breastplate(dark, tr)
    f.tubecloth(cloth(SOOT, asset="caban"), f.z("belt"), 0.55, -172, 172, ease=0.03, flare=0.09, folds=7, amp=0.012, rows=18)
    f.gorget(low, tr)
    f.pauldron(dark, trim=tr, size=1.3, lames=2, flange=0.03)
    f.tassets(low, tr, long=0.22, rows=2, at=(-88, -42, 42, 88), ease=0.045)
    f.belt(leather(TAR), buckle=tr)
    for s in "lr":
        f.plate("arm" + s, 1.15, 1.95, low, trim=tr, flare=0.012)
        f.plate("leg" + s, 1.08, 1.9, off=0.027, mat=low, trim=tr, ridge=0.016)
    f.helm(low, tr, nasal=True, cheeks=0.09, neck=0.04, crest="fin", crest_mat=tr)
    burn = plain(e, emit={1: 0, 2: 1.8, 3: 6, 4: 7, 5: 9}[n], noise=0) if n > 1 else None
    f.sword(metal((0.42, 0.41, 0.42), rust=0.05), L=0.98, w=0.066, guard=0.23, hilt=tr, hand=0.24, fuller=burn, edge=burn if n > 2 else None)
    if n > 2:
        line = f.held([(0, y, z) for z in np.linspace(0.1, 1.0, 40) for y in (-0.025, 0, 0.025)], (-0.1, 0, 0))
        f.flames(line, {3: 0.09, 4: 0.14, 5: 0.2}[n], (1.0, 0.34, 0.05), {3: 3, 4: 4, 5: 5}[n], n={3: 900, 4: 1500, 5: 2200}[n], r=0.003)
    if n > 3:
        f.motes((0, 0, 0.9), (0.35, 0.3, 0.5), 60 if n == 4 else 170, plain(e, emit=8, noise=0))
    if n == 5:
        f.wings((1.0, 0.36, 0.07), 2.4, span=1.05)
        ring = [(math.cos(a) * 0.55, math.sin(a) * 0.55, 0.01) for a in np.linspace(0, 6.28, 90)]
        f.flames(ring, 0.22, (1.0, 0.34, 0.05), 4, n=2600, r=0.004)


for _n in range(1, 6):
    FIG["light%d" % _n] = {"fn": (lambda f, n=_n: light(f, n)), "body": MAN, "glow": _n > 1, "bust": False}


# ------------------------------------------------------------------ 5 pieces: how many slots show; each new piece from another set

def pieces(f, n):
    from gear_kit import cloth, leather, metal, plain
    iron, br = metal(IRON, rust=0.3), metal(BRONZE, rust=0.15, rough=0.4)
    bone, shell = plain(BONE, rough=0.55), plain((0.66, 0.60, 0.55), rough=0.3, coat=0.4)
    face(f, "swept" if n == 1 else None, DARK, "short")
    f.shirt(cloth((0.50, 0.42, 0.30), pat="quilt", size=0.34, wear=0.8), hem=0.95, sleeve=1.9, ease=0.02, bag=0.004)      # the body: a quilted coat
    f.tubecloth(cloth((0.50, 0.42, 0.30), pat="quilt", size=0.34, wear=0.8), f.z("belt") + 0.03, 0.66, -172, 172, ease=0.03, flare=0.08, folds=5, amp=0.006, rows=16)
    f.trousers(cloth(SLATE, asset="caban"), to=1.64 if n < 4 else 1.4)
    if n < 4:
        f.boots(leather(BROWN), top=1.6)
        f.belt(leather(TAR), h=0.03)
    if n >= 2:                                                     # head: a brimmed iron hat
        f.helm(iron, br, brim=(0.055, 0.018), neck=-0.03, brow=0.058)
    if n >= 3:                                                     # shoulders, and a cloak
        f.pauldron(leather(BROWN), size=1.15, lames=2, trim=br, ridge=0.0)
        f.cape(cloth(SEA, asset="caban", wear=0.7), z1=0.32, spread=76)
    if n >= 4:                                                     # hands, feet, waist
        f.gloves(leather(TAR))
        for s in "lr":
            f.plate("arm" + s, 1.2, 1.95, iron, trim=br, flare=0.02)
            f.plate("leg" + s, 1.05, 1.9, off=0.027, mat=iron, trim=br, ridge=0.016)
        f.boots(leather(TAR), top=1.3)
        f.belt(leather((0.36, 0.13, 0.09)), buckle=br, h=0.065)
        f.pouch(54, leather(TAN))
        f.pouch(-58, leather(BROWN), w=0.042)
    if n >= 5:                                                     # off hand, neck, tabard, trinkets
        f.tubecloth(cloth(MADDER, asset="caban"), f.z("belt") - 0.02, 0.42, -16, 16, ease=0.055, flare=0.08, folds=3, amp=0.006, rows=18, cols=14, trim=br)
        f.shield(cloth(SEA, wear=1.0, scale=1.0), iron, size=0.27)
        f.gorget(iron, br)
        f.charms((-30, -78, 30, 80), [bone, shell])
        y = f.H["spine_03"][1]
        f.strap([(-0.13, y - 0.05, 1.50), (-0.05, y - 0.22, 1.36), (0.08, y - 0.22, 1.20), (0.17, y - 0.1, 1.08)], 0.045, leather(TAR), ease=0.03, trim=br)
        f.charms((-22, 0, 22), [bone, shell], z=1.45, L=0.07, seed=9)
    f.sword(metal(STEEL, rust=0.15), L=0.82, w=0.056, guard=0.2, hilt=br)


for _n in range(1, 6):
    FIG["pieces%d" % _n] = {"fn": (lambda f, n=_n: pieces(f, n)), "body": MAN, "glow": False, "bust": False}


# ------------------------------------------------------------------ 6 classes: the same coat on all three, then a dye each (3-5: way2, way3, way5)

def samecoat(f, dye, cls):
    from gear_kit import cloth, leather, metal, plain
    face(f, {"sellsword": "swept", "ashcaller": "tail", "saltbinder": "long"}[cls], {"sellsword": DARK, "ashcaller": RED, "saltbinder": GREY}[cls], None if cls == "ashcaller" else "short")
    c, j = cloth(dye[0], wear=0.8), leather(dye[1])
    f.shirt(c, bag=0.008)
    f.trousers(cloth(dye[2], asset="caban"))
    f.boots(leather(TAR), top=1.3)
    f.breastplate(j, trim=leather(TAR), off=0.022, bottom=1.0, ridge=0.004, neck=1.5, wide=0.17)
    f.tubecloth(j, f.z("waist") - 0.04, 0.80, -165, 165, ease=0.026, flare=0.05, folds=5, amp=0.006, rows=12, trim=leather(TAR), grow=0.0)
    f.pauldron(j, size=0.72, lames=1, trim=leather(TAR), ridge=0.0)
    f.belt(leather(TAR), buckle=metal(BRONZE))
    if cls == "sellsword":
        f.sword(metal(STEEL, rust=0.25), L=0.72, w=0.052, guard=0.17, hilt=metal(BRONZE, rust=0.1))
    else:
        f.staff(plain((0.26, 0.19, 0.13) if cls == "ashcaller" else (0.5, 0.46, 0.39), rough=0.9), up=0.5, down=1.14)


for _c, _b, _d in (("sellsword", MAN, (MADDER, BROWN, SLATE)), ("ashcaller", WOMAN, (ASH, TAR, SOOT)), ("saltbinder", ELDER, (SALT, (0.30, 0.36, 0.33), SEA))):
    FIG["class1_" + _c] = {"fn": (lambda f, c=_c: samecoat(f, (MADDER, BROWN, SLATE), c)), "body": _b, "glow": False, "bust": False}
    FIG["class2_" + _c] = {"fn": (lambda f, c=_c, d=_d: samecoat(f, d, c)), "body": _b, "glow": False, "bust": False}


# ------------------------------------------------------------------ 7 you: who the hero can be

FAIRSKIN, OLIVE, TANSKIN, UMBER, DEEP = (0.72, 0.54, 0.45), (0.62, 0.46, 0.34), (0.54, 0.37, 0.26), (0.38, 0.25, 0.17), (0.25, 0.165, 0.12)
BASE_M = dict(sex=1.0, muscle=0.66, weight=0.45, age=0.08)
BASE_F = dict(sex=0.0, muscle=0.56, weight=0.42, age=0.04, height=1.72)
YOU = {}
for _i, _b in enumerate((BASE_M, BASE_F, BASE_M, BASE_F)):
    YOU["you1_%d" % _i] = (_b, FAIRSKIN, "cropped" if _i % 2 == 0 else "tail", DARK, None, None)
    YOU["you2_%d" % _i] = (_b, FAIRSKIN, ("swept", "long", "topknot", "crop side")[_i], (DARK, RED, FAIR, GREY)[_i], None, None)
    YOU["you3_%d" % _i] = (_b, (OLIVE, DEEP, FAIRSKIN, TANSKIN)[_i], ("crop side", "tail", "long", "topknot")[_i], (DARK, DARK, FAIR, DARK)[_i], ("short", None, "long", None)[_i], ("scar", "salt", None, "ash")[_i])
_faces = (dict(race={"african": 1.0}, age=0.15, face={"head/head-square": 0.6, "chin/chin-width-incr": 0.6, "nose/nose-width2-incr": 0.4}),
          dict(race={"asian": 1.0}, age=0.05, face={"head/head-oval": 0.6, "cheek/*-cheek-bones-incr": 0.5}),
          dict(race={"caucasian": 1.0}, age=0.85, face={"nose/nose-hump-incr": 1.0, "nose/nose-scale-depth-incr": 0.5, "head/head-rectangular": 0.7, "cheek/*-cheek-volume-decr": 0.8}),
          dict(race={"caucasian": 1.0}, age=0.6, face={"head/head-round": 0.8, "nose/nose-point-up": 0.6, "chin/chin-width-incr": 0.4}))
_looks = ((DEEP, "cropped", DARK, "short", None), (OLIVE, "topknot", DARK, None, "salt"), (FAIRSKIN, "long", GREY, "great", "scar"), (TANSKIN, "swept", GREY, None, None))
_build = (dict(muscle=1.0, weight=0.62, height=1.95), dict(muscle=0.45, weight=0.22, height=1.62), dict(muscle=0.35, weight=0.30, height=1.76), dict(muscle=0.6, weight=0.92, height=1.70))
for _i, _b in enumerate((BASE_M, BASE_F, BASE_M, BASE_F)):
    YOU["you4_%d" % _i] = ({**_b, **_faces[_i]}, *_looks[_i])
    YOU["you5_%d" % _i] = ({**_b, **_faces[_i], **_build[_i]}, *_looks[_i])


def you(f, hair, col, beard, mark):
    from gear_kit import cloth, leather, metal
    face(f, hair, col, beard)
    f.shirt(cloth(LINEN, wear=0.8), bag=0.008)
    f.trousers(cloth(SLATE, asset="caban"))
    f.boots(leather(BROWN))
    f.belt(leather(TAR), buckle=metal(IRON))
    if mark:
        rgb = {"scar": (0.62, 0.34, 0.29), "salt": (0.80, 0.82, 0.78), "ash": (0.10, 0.09, 0.09)}[mark]
        x = abs(f.eye_l[0] - f.eye_r[0]) / 2
        lines = {"scar": [[(-x - 0.016, 0.046), (-x - 0.009, 0.012), (-x + 0.004, -0.05)]],
                 "salt": [[(s * x, -0.017), (s * (x + 0.003), -0.034), (s * (x + 0.001), -0.052)] for s in (-1, 1)] + [[(0.0, 0.062), (0.001, 0.045), (0.0, 0.022)]],
                 "ash": [[(-x - 0.034, 0.010), (-x, -0.010), (0.0, -0.006), (x, -0.010), (x + 0.034, 0.010)], [(-x - 0.028, -0.012), (-x + 0.004, -0.026)], [(x + 0.028, -0.012), (x - 0.004, -0.026)]]}[mark]
        f.mark(lines, rgb, {"scar": 0.005, "salt": 0.010, "ash": 0.013}[mark])


for _k, (_b, _s, _h, _c, _bd, _mk) in YOU.items():
    FIG[_k] = {"fn": (lambda f, a=(_h, _c, _bd, _mk): you(f, *a)), "body": _b, "skin": _s, "glow": False, "bust": True,
               "eyes": "darkbrown" if _s in (DEEP, OLIVE) else "brown" if _s == TANSKIN else ("grey", "green", "blue", "brownlight")[int(_k[-1])]}


# ------------------------------------------------------------------ rendering

def render(prefixes):
    import time
    from gear_body import EASE, Body
    import gear_kit as K

    def charms_at(f, at, mats, L):
        import random
        import numpy as np
        rnd = random.Random(5)
        for i in range(4):
            a = np.array(at) + [rnd.uniform(-0.02, 0.02), rnd.uniform(-0.01, 0.01), 0]
            q = a - [0, 0, L * rnd.uniform(0.6, 1.2)]
            K.tube([a, q], 0.002, K.leather((0.3, 0.22, 0.15)))
            for j in range(2):
                K.ball(q + [0, 0, 0.022 * j], 0.012 * rnd.uniform(0.8, 1.3), rnd.choice(mats), squash=(1, 0.6, rnd.uniform(0.9, 1.7)), seg=10)
    K.Figure.charms_at = charms_at
    os.makedirs(OUT, exist_ok=True)
    draft = bool(os.environ.get("RENDER_DRAFT"))
    names = [n for n in FIG if any(n.startswith(p) for p in prefixes)]
    if "SHARD" in os.environ:                    # SHARD=0/3: every third figure, so runs may stand side by side
        i, n = map(int, os.environ["SHARD"].split("/"))
        names = names[i::n]
    for name in names:
        t = time.time()
        s = FIG[name]
        try:
            small = bool(os.environ.get("GAME_ONLY"))           # only the figures at the game's size
            sc = K.stage(*BIG[:2], tall=BIG[2], samples=16 if draft else 36)
            if draft:                                                    # half size, no small figure: a look, and the cloth is then in the cache
                sc.render.resolution_percentage = 50
            f = K.Figure(Body(**s["body"], **({"pose": EASE} if s["bust"] else {})), rgb=s.get("skin", (0.64, 0.46, 0.36)), age=s["body"].get("age", 0), sex=s["body"].get("sex", 1.0), race=s["body"].get("race"), eyes=s.get("eyes", "brown"))
            s["fn"](f)
            made = time.time() - t
            if not small:
                K.shoot(os.path.join(OUT, name + ".png"), s["glow"])
            if s["bust"] and not small:
                h = s["body"].get("height", 1.83)
                K.camera(*BUST[:2], BUST[2], 6, -28, -(h - 0.47) / BUST[2])
                K.shoot(os.path.join(OUT, name + "_bust.png"))
            if name[:4] in ("way3", "way4") and not small:
                K.camera(*CLOSE, 7, -26, -0.60)
                K.shoot(os.path.join(OUT, name + "_close.png"), s["glow"])
            if draft:
                print("%s built %.0f, in all %.0f s" % (name, made, time.time() - t), flush=True)
                continue
            sc.cycles.samples = 16                         # drawn at 3x and shrunk
            K.camera(*GAME[:2], GAME[2], math.degrees(math.asin(64 / 96)), -24, 0.2)
            K.game_light(-24)
            K.shoot(os.path.join(OUT, name + "_game.png"), s["glow"])
            print("%s built %.0f, in all %.0f s" % (name, made, time.time() - t), flush=True)
        except Exception:
            import traceback
            print("FAILED", name)
            traceback.print_exc()


if __name__ == "__main__":
    if sys.argv[1:2] == ["render"]:
        render(sys.argv[2:] or [""])
    elif sys.argv[1:2] == ["sheets"]:
        import gear_sheets
        gear_sheets.all_sheets(sys.argv[2:])
    else:
        print(__doc__)
