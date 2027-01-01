#!/usr/bin/env python3
"""The Weighmaster (owner request, 2026-12-07): SKILLS.md's balance model.

Every number is in basic hits: H is one average `hero_roll(1.0)` before the class's `dmg_mult` (at level 15
with the Den Mother's Fang and the Cinder Ring, about 28 damage). Each of SKILLS.md's nine builds is fought
twice by a bot that casts its abilities in its own order when they are ready and it has the mana, and swings
otherwise (the Attack clip is 0.65 s, the Cast clip 0.5 s):

  boss   one foe of 200 H (no stun, no freeze, chill halved); seconds to kill it
  pack   six foes of 12 H each, round the hero; seconds to clear them

and weighed once for toughness: effective health over a 30 s fight with four foes biting, counting
damage taken (Iron Skin, Hold the Line, Ash Ward's mana), healing (Brine Mend, leech, Spoils of War,
Blood Tithe) and bites prevented (stuns, freezes, chills, the Captain's roar). Movement is not modelled
but for two allowances: Cinder Step's free seconds, and the Sniper and the Blight, who fight from 4-6
tiles, taking 15% fewer bites. Self-buffs (Iron Skin, Ash Ward, Brine Mend, Cinder Step) count only in
toughness; their numbers are at rank 3. Level 15, 14 talent points, every stone polished or cut as the
build lists it.

    python3 tools/balance.py            # the table and the fairness checks
    python3 tools/balance.py --md       # the same as a markdown table (SKILLS.md section 9)

Fair, as SKILLS.md section 9 sets it: each build leads its class in the axis it is for, and every build's
power (the geometric mean of boss speed, pack speed and toughness, each against the geometric mean of the nine) lies
within +-15% of 1.0. A build outside it prints OUT. It never fails (exit 0).
"""
import math
import sys

SWING, CAST, DT = 0.65, 0.5, 0.05
LEVEL = 15
POINTS = LEVEL - 1
H_HP = 28.0              # one basic hit in HP at level 15 (4-8 base, +14 from levels, the Fang 5-8, the Cinder Ring 2)

CLASSES = {   # data/classes.gd, with SKILLS.md's hp_per_level and mp_per_level
    "sellsword": {"hp": 80, "hp_lv": 12, "mp": 30, "mp_lv": 2, "basic": 1.0, "regen": 0.0},
    "ashcaller": {"hp": 55, "hp_lv": 7, "mp": 90, "mp_lv": 6, "basic": 0.6, "regen": 0.0},
    "saltbinder": {"hp": 68, "hp_lv": 9, "mp": 70, "mp_lv": 4, "basic": 0.8, "regen": 0.0},
}
GEAR_HP = 63            # the Emberhide Vest, the Cinder Ring and the Emberbrush Helm (T219)
RANK3 = 1.2             # an ability at rank 3: +20% to its main number

AB = {   # SKILLS.md section 4, rank 1
    "cleave": dict(mult=1.5, cd=6.0, mana=8, reach="front3",
                   power=dict(strikes=2, gap=0.5, crit=0.30)),   # T141: its power move, two strikes with more crit
    "shoulder_rush": dict(mult=1.2, cd=8.0, mana=6, reach="one", stun=1.0),
    "iron_skin": dict(cd=20.0, mana=10, dur=5.0, taken=0.5),
    "sunder": dict(mult=3.0, cd=10.0, mana=10, reach="one", execute=0.3),
    "firebolt": dict(mult=2.0, cd=4.0, mana=6, reach="one"),
    "flashfire": dict(mult=1.5, cd=6.0, mana=12, reach="all"),
    "ash_ward": dict(cd=20.0, mana=10, dur=10.0, share=0.5, per_mana=2),
    "cinder_step": dict(cd=15.0, mana=8),
    "salt_charm": dict(mult=1.2, cd=2.0, mana=5, reach="one",
                       power=dict(reach=10, spin=True)),   # T152: its power move, doubled, at every foe within 10
    "brine_mend": dict(cd=15.0, mana=12, dur=5.0, heal=0.25),
    "bind_drowned": dict(cd=45.0, mana=20, dur=40.0, cap=0.5, sailor=0.35, crew=5, every=4.0, swing=1.4),
    "bitter_mark": dict(cd=12.0, mana=10, dur=8.0, amp=0.2, dot=0.25),
}

STONES = {   # SKILLS.md section 6, by grade: rough, cut, polished
    "toadstone": [0.25, 0.35, 0.50],      # poison: this share of each hit over 5 s, doses stack (5 at most)
    "coal_garnet": [0.20, 0.30, 0.40],    # scorch: this share over 3 s; a scorched foe that dies bursts what is left on two beside it
    "thunder_egg": [0.20, 0.30, 0.40],    # shock: this chance to arc 60% of the hit to another foe
    "bloodstone": [0.09, 0.14, 0.18],     # leech: this share of the ability's damage heals you
    "rime_pearl": [0.30, 0.40, 0.50],     # chill: bites this much slower for 3 s; 3 chilled hits in 3 s freeze
    "hagstone": [0.05, 0.08, 0.12],       # ward: a barrier of this share of max HP for 5 s, once every 6 s
}
LEECH_CAP = 0.03        # of max HP a second, all leech together

# The nine builds (SKILLS.md section 8): talents (id: ranks, 14 points), the order the bot casts in, the
# ability marked for kill power, and the stones (ability -> [(stone, grade 0-2)]; "basic" is the Strike's).
BUILDS = {
    "Reaper": dict(cls="sellsword", axis="pack",
        talents={"keen_edge": 3, "wide_arc": 1, "whirling_steel": 3, "reaper": 1, "toughened": 3, "unbroken": 1, "hold_fast": 2},
        prio=["cleave", "iron_skin", "shoulder_rush", "sunder"], mark="cleave",
        stones={"cleave": [("coal_garnet", 2), ("bloodstone", 2)], "basic": [("bloodstone", 1)]}),
    "Anvil": dict(cls="sellsword", axis="tough",
        talents={"toughened": 3, "thorned_skin": 1, "hold_fast": 3, "iron_call": 1, "keen_edge": 3, "wide_arc": 1, "whirling_steel": 2},
        prio=["iron_skin", "cleave", "shoulder_rush", "sunder"], mark="iron_skin",
        stones={"iron_skin": [("hagstone", 2)], "cleave": [("rime_pearl", 2), ("bloodstone", 1)], "basic": [("bloodstone", 1)]}),
    "Duellist": dict(cls="sellsword", axis="boss",
        talents={"rush_force": 3, "long_charge": 1, "headsman": 3, "relentless": 1, "keen_edge": 3, "deep_cut": 1, "whirling_steel": 2},
        prio=["sunder", "shoulder_rush", "cleave", "iron_skin"], mark="sunder",
        stones={"sunder": [("toadstone", 2), ("bloodstone", 1)], "basic": [("toadstone", 1)]}),
    "Sniper": dict(cls="ashcaller", axis="boss",
        talents={"kindling": 3, "searing_mark": 1, "quick_spark": 3, "leaping_flame": 1, "dense_ash": 3, "cinder_veil": 1, "deep_well": 2},
        prio=["firebolt", "flashfire", "ash_ward"], mark="firebolt", far=5,
        stones={"firebolt": [("toadstone", 2), ("thunder_egg", 1)], "flashfire": [("bloodstone", 1)]}),
    "Pyre": dict(cls="ashcaller", axis="pack",
        talents={"searing": 3, "burning_ground": 1, "spark_eye": 3, "backdraft": 1, "kindling": 3, "wildfire": 1, "quick_spark": 2},
        prio=["flashfire", "firebolt", "ash_ward"], mark="flashfire", far=1,
        stones={"flashfire": [("coal_garnet", 2), ("bloodstone", 2)], "firebolt": [("thunder_egg", 1)]}),
    "Battle-mage": dict(cls="ashcaller", axis="tough",
        talents={"dense_ash": 3, "burning_ward": 1, "deep_well": 3, "rekindle": 1, "searing": 3, "wide_ring": 1, "spark_eye": 2},
        prio=["ash_ward", "flashfire", "firebolt"], mark="flashfire", far=1,
        stones={"flashfire": [("bloodstone", 2), ("rime_pearl", 1)], "ash_ward": [("hagstone", 1)], "firebolt": [("coal_garnet", 1)]}),
    "Blight": dict(cls="saltbinder", axis="pack",
        talents={"sharp_salt": 3, "marsh_rot": 1, "quick_hand": 3, "creeping_blight": 1, "deep_brine": 3, "quick_mend": 1, "bitterness": 2},
        prio=["bitter_mark", "salt_charm", "brine_mend"], mark="salt_charm",
        stones={"salt_charm": [("toadstone", 2), ("coal_garnet", 1)]}),
    "Tidewarden": dict(cls="saltbinder", axis="tough",
        talents={"deep_brine": 3, "salt_circle": 1, "bitterness": 3, "blood_tithe": 1, "sharp_salt": 3, "salt_shards": 1, "quick_hand": 2},
        prio=["bitter_mark", "brine_mend", "salt_charm"], mark="brine_mend",
        stones={"salt_charm": [("bloodstone", 2), ("rime_pearl", 1)], "brine_mend": [("hagstone", 1)]}),
    "Drowned Lord": dict(cls="saltbinder", axis="boss",
        talents={"crews_might": 3, "long_binding": 1, "swift_tide": 3, "grasping_deep": 1, "deep_brine": 3, "salt_circle": 1, "bitterness": 2},
        prio=["bind_drowned", "bitter_mark", "salt_charm", "brine_mend"], mark="bind_drowned",
        stones={"bind_drowned": [("rime_pearl", 2), ("coal_garnet", 1)], "salt_charm": [("bloodstone", 1)]}),
}


def r(build, tid):
    return build["talents"].get(tid, 0)


class Fight:
    def __init__(self, name, n, foe_hp, boss):
        b = self.b = BUILDS[name]
        c = self.c = CLASSES[b["cls"]]
        self.boss = boss
        self.foes = [dict(hp=foe_hp, max=foe_hp, dots=[], chill=[], marked=0.0) for _ in range(n)]
        self.max_hp = c["hp"] + c["hp_lv"] * (LEVEL - 1) + GEAR_HP
        self.max_mp = c["mp"] + c["mp_lv"] * (LEVEL - 1) + 15 * r(b, "deep_well")
        self.mp = self.max_mp
        self.cd = {}
        self.t = 0.0
        self.busy = 0.0
        self.power = 0
        self.swings = 0
        self.leech = 0.0
        self.crew = None
        self.patch = 0.0

    # ---- the build's numbers
    def crit(self, ab):
        b = self.b
        c = 0.0
        if self.b["cls"] == "ashcaller" and ab != "basic":
            c += 0.10 + 0.05 * r(b, "spark_eye")
        return c

    def mult(self, ab):
        b, a = self.b, AB.get(ab, {})
        if ab == "basic":
            return self.c["basic"]
        m = a["mult"] * RANK3
        m *= 1 + {"cleave": 0.1 * r(b, "keen_edge"), "shoulder_rush": 0.2 * r(b, "rush_force"),
                  "firebolt": 0.15 * r(b, "kindling"), "flashfire": 0.2 * r(b, "searing"),
                  "salt_charm": 0.15 * r(b, "sharp_salt")}.get(ab, 0.0)
        if ab == "cleave" and r(b, "reaper"):
            m = 1.4 * RANK3 * (1 + 0.1 * r(b, "keen_edge"))
        if ab in ("firebolt", "flashfire"):
            m *= 1 + 0.02 * b.get("far", 0)       # Far Burning
        return m

    def cooldown(self, ab):
        b, a = self.b, AB[ab]
        cd = a["cd"]
        if ab == "cleave":
            cd = (4.5 if r(b, "reaper") else 6.0) - 0.3 * r(b, "whirling_steel")
        if ab == "firebolt":
            cd -= 0.5 * r(b, "quick_spark")
        if ab == "salt_charm":
            cd -= 0.15 * r(b, "quick_hand")
        if ab == "cinder_step" and r(b, "cinder_veil"):
            cd -= 5.0
        return cd

    def targets(self, ab, main):
        live = [f for f in self.foes if f["hp"] > 0]
        a = AB.get(ab, {})
        reach = a.get("reach", "one")
        b = self.b
        if ab == "cleave" and (r(b, "wide_arc") or r(b, "reaper")):
            reach = "all"
        if ab == "flashfire":
            reach = "all"
        if reach == "all":
            return [(f, 1.0) for f in live]
        if reach == "front3":
            return [(f, 1.0) for f in live[:3]]
        out = [(main, 1.0)]
        others = [f for f in live if f is not main]
        if ab == "firebolt" and r(b, "wildfire"):
            out += [(f, 0.5) for f in others[:2]]
        if ab == "firebolt" and r(b, "leaping_flame"):
            out += [(f, 0.5) for f in others[:2]]
        if ab == "salt_charm" and r(b, "salt_shards"):
            out += [(f, 0.6) for f in others[:3]]
        if ab == "shoulder_rush" and r(b, "battering_ram"):
            out += [(f, 1.0) for f in others[:2]]
        return out

    # ---- hits, riders, deaths
    def hit(self, foe, m, ab, power=1.0, more=0.0):
        if foe["hp"] <= 0:
            return 0.0
        d = m * (1 + self.crit(ab) + more) * power
        if foe["marked"] > 0:
            d *= 1 + AB["bitter_mark"]["amp"] + 0.05 * r(self.b, "bitterness")
        if ab == "sunder" and foe["hp"] < foe["max"] * (0.3 + 0.05 * r(self.b, "headsman")):
            d *= 2
        if ab == "cleave" and r(self.b, "deep_cut"):
            foe["dots"].append([d * 0.4 / 4, 4.0, "bleed"])
        if ab == "salt_charm" and r(self.b, "marsh_rot"):
            self.dot(foe, d * 0.25, 4.0, "rot")
        if ab == "firebolt" and r(self.b, "searing_mark"):
            self.dot(foe, d * 0.4, 4.0, "burn")
        for st, g in self.b["stones"].get(ab, []):
            v = STONES[st][g]
            if st == "toadstone":
                doses = [x for x in foe["dots"] if x[2] == "poison"]
                if len(doses) >= 5:
                    foe["dots"].remove(doses[0])
                self.dot(foe, d * v, 5.0, "poison")
            elif st == "coal_garnet":
                self.dot(foe, d * v, 3.0, "scorch")
            elif st == "thunder_egg":
                others = [f for f in self.foes if f["hp"] > 0 and f is not foe]
                if others:
                    self.damage(others[0], d * 0.6 * v, "arc")
            elif st == "bloodstone":
                self.leech += d * v
        self.damage(foe, d, ab)
        return d

    def dot(self, foe, total, secs, kind):
        if r(self.b, "lingering_salt") or self.b["cls"] == "saltbinder":
            secs *= 1.25                          # Lingering Salt (L2): the same damage a second, a quarter longer
            total *= 1.25
        foe["dots"].append([total / secs, secs, kind])

    def damage(self, foe, d, src):
        was = foe["hp"]
        foe["hp"] -= d
        if was > 0 >= foe["hp"]:
            self.died(foe)
            if src == "bind_drowned" and r(self.b, "press_gang") and self.crew and not self.boss:
                up = self.crew["turned"]           # T130: it rises 0.8 s later, for 12 s, six at most
                up.append([12.0 + 0.8, 0.8 + 2.0])
                del up[:-6]

    def died(self, foe):
        self.power = min(5, self.power + 1)
        if any(x[2] == "scorch" for x in foe["dots"]):
            burst = sum(x[0] * x[1] for x in foe["dots"] if x[2] == "scorch")
            for f in [f for f in self.foes if f["hp"] > 0][:2]:     # the two beside it
                self.damage(f, burst, "burst")
        if r(self.b, "creeping_blight") and foe["dots"]:
            live = [f for f in self.foes if f["hp"] > 0][:2]
            for f in live:
                f["dots"] += [list(x) for x in foe["dots"] if x[1] > 0]

    # ---- the bot
    def ready(self, ab):
        return self.cd.get(ab, 0.0) <= 0 and self.mp >= AB[ab]["mana"]

    def cast(self, ab, main):
        self.mp -= AB[ab]["mana"]
        self.cd[ab] = self.cooldown(ab)
        self.busy = CAST
        power = 1.0
        strikes, more, wide = 1, 0.0, False
        if ab == self.b["mark"]:
            power = 2.0 if self.power >= 5 else 1 + 0.1 * self.power
            if self.power >= 5:
                self.power = 0
                pw = AB[ab].get("power", {})
                if "strikes" in pw:   # T141: Cleave's power move: two strikes with +30% crit, not doubled
                    power, strikes, more = 1.0, pw["strikes"], pw["crit"]
                wide = "reach" in pw   # T152: Salt Charm's: still doubled, each foe within 10 struck once
        if ab == "bind_drowned":
            # T139b: Long Binding keeps him up until he falls (the model never lets him fall)
            self.crew = dict(life=float("inf") if r(self.b, "long_binding") else AB[ab]["dur"], sailors=0,
                             raise_t=0.0, swing=[0.0], turned=[], power=power)
            return
        if ab == "bitter_mark":
            main["marked"] = AB[ab]["dur"]
            self.dot(main, AB[ab]["dot"] * AB[ab]["dur"] * RANK3 * power, AB[ab]["dur"], "salt")
            return
        if "mult" not in AB[ab]:
            return
        m = self.mult(ab)
        tg = [(f, 1.0) for f in self.foes if f["hp"] > 0] if wide else self.targets(ab, main)
        for k in range(strikes):   # a later strike falls on the foes the first struck that still live (hit skips the dead)
            for f, share in tg:
                self.hit(f, m * share, ab, power, more)
        if ab == "flashfire" and r(self.b, "burning_ground"):
            self.patch = 4.0
        if ab == "shoulder_rush" and r(self.b, "relentless"):
            self.cd["sunder"] = 0.0

    def step(self):
        live = [f for f in self.foes if f["hp"] > 0]
        if not live:
            return False
        main = min(live, key=lambda f: f["hp"])
        self.t += DT
        self.busy -= DT
        for k in self.cd:
            self.cd[k] -= DT
        regen = 0.5 + 0.02 * self.max_mp
        self.mp = min(self.max_mp, self.mp + regen * DT)
        for f in live:
            f["marked"] -= DT
            for x in f["dots"]:
                if x[1] > 0:
                    self.damage(f, x[0] * DT, x[2])
                    x[1] -= DT
            if self.patch > 0 and r(self.b, "burning_ground"):
                self.damage(f, 0.25 * DT, "ground")
        self.patch -= DT
        if r(self.b, "burning_ward"):                         # biters take 0.3 H a bite while the ward is up (60%)
            for f in live[:4]:
                self.damage(f, 0.3 * 0.6 / 1.5 * DT, "ward")
        if self.crew:
            self.crew_step(main)
        if self.busy > 0:
            return True
        for ab in self.b["prio"]:
            if ab in ("iron_skin", "ash_ward", "brine_mend", "cinder_step"):
                continue                      # no damage: weighed in toughness()
            if ab == "bind_drowned" and self.crew:
                continue
            if ab == "bitter_mark" and main["marked"] > 0:
                continue
            if self.ready(ab):
                self.cast(ab, main)
                return True
        self.busy = SWING
        self.swings += 1
        m = self.c["basic"]
        if self.b["cls"] == "sellsword":
            self.mp = min(self.max_mp, self.mp + 1)           # Heavy Hand: a hit restores 1 mana
            if self.swings % 4 == 0:
                m *= 2
                self.power = min(5, self.power + 1)           # ... and every 4th stokes Fury
        self.hit(main, m, "basic")
        return True

    def crew_step(self, main):
        cw, a, b = self.crew, AB["bind_drowned"], self.b
        cw["life"] -= DT
        if cw["life"] <= 0:
            self.crew = None
            return
        cw["raise_t"] -= DT
        if cw["raise_t"] <= 0 and cw["sailors"] < a["crew"]:
            cw["sailors"] += 1
            cw["swing"].append(0.9)
            cw["raise_t"] = a["every"] - 1.0 * r(b, "swift_tide")
        mult = (1 + 0.1 * r(b, "crews_might")) * cw["power"] * RANK3
        for i in range(len(cw["swing"])):
            cw["swing"][i] -= DT
            if cw["swing"][i] <= 0:
                cw["swing"][i] = a["swing"]
                live = [f for f in self.foes if f["hp"] > 0]
                tgt = live[i % len(live)] if live else None
                if tgt:
                    self.hit(tgt, a["cap"] * mult * (1 if i == 0 else a["sailor"]), "bind_drowned")
        for t in list(cw["turned"]):               # T130: a turned one hits for 0.12 H (half a foe's blow) every 2 s
            t[0] -= DT
            t[1] -= DT
            live = [f for f in self.foes if f["hp"] > 0]
            if t[1] <= 0 and t[0] > 0 and live:
                t[1] = 2.0
                self.damage(live[0], 0.12, "bind_drowned")     # its kills rise too
        cw["turned"] = [t for t in cw["turned"] if t[0] > 0]
        if r(b, "grasping_deep") and cw["sailors"] >= a["crew"]:
            for f in self.foes:
                if f["hp"] > 0:
                    self.damage(f, 0.2 * mult * DT, "hands")


def fight(name, n, foe_hp, boss):
    f = Fight(name, n, foe_hp, boss)
    while f.step():
        if f.t > 600:
            break
    leech = min(f.leech * H_HP / f.t, LEECH_CAP * f.max_hp)
    return f.t, leech / f.max_hp, f


def toughness(name, leech_share):
    """Effective health over 30 s with four foes biting (H units of incoming damage are irrelevant: ratios)."""
    b = BUILDS[name]
    c = CLASSES[b["cls"]]
    f = Fight(name, 1, 1, False)
    hp, mp = f.max_hp, f.max_mp
    taken = 1.0
    if b["cls"] == "sellsword":
        skin = (AB["iron_skin"]["dur"] + r(b, "toughened")) * RANK3 / AB["iron_skin"]["cd"]
        taken *= 1 - skin * AB["iron_skin"]["taken"]
        per = 0.05 + 0.02 * r(b, "hold_fast")
        cap = 0.25 + 0.05 * r(b, "hold_fast")
        taken *= 1 - min(cap, per * 4 * (2 if r(b, "iron_call") else 1))
    prevented = 0.0
    for ab, stones in b["stones"].items():
        for st, g in stones:
            if st == "rime_pearl":
                prevented += STONES[st][g] * (0.6 if ab in ("cleave", "flashfire", "salt_charm") else 0.3)
    if r(b, "long_charge") or r(b, "battering_ram"):
        prevented += 0.05
    if b["cls"] == "ashcaller":
        prevented += 0.2 if r(b, "cinder_veil") else 0.13    # Cinder Step: two free seconds a blink
    if name in ("Sniper", "Blight"):
        prevented += 0.15                                      # they fight from 4-6 tiles: fewer foes reach them
    if r(b, "backdraft"):
        prevented += 0.15
    if b["cls"] == "saltbinder" and "bind_drowned" in b["prio"]:
        prevented += 0.3 if r(b, "hard_crew") else 0.2     # the roar: bites on the Captain, not you
    if r(b, "grasping_deep") or r(b, "press_gang"):
        prevented += 0.1                                      # slowed, or blows spent on the turned
    taken *= 1 - min(0.6, prevented)
    ehp = hp / taken
    if b["cls"] == "ashcaller":                                # Ash Ward: mana pays share of each hit
        share = AB["ash_ward"]["share"]
        pool = mp + 30 * (0.5 + 0.02 * mp)
        up = min(1.0, AB["ash_ward"]["dur"] * RANK3 / AB["ash_ward"]["cd"])
        per_mana = AB["ash_ward"]["per_mana"] - 0.25 * r(b, "dense_ash")
        ehp += min(pool / per_mana, ehp * share * up / (1 - share * up))
        if r(b, "rekindle"):
            ehp += 0.5 * hp
    heal = 0.0
    if b["cls"] == "saltbinder":
        mend = (AB["brine_mend"]["heal"] + 0.03 * r(b, "deep_brine")) * RANK3
        heal += mend * 30 / (AB["brine_mend"]["cd"] - (3 if r(b, "quick_mend") else 0)) * 1.2   # Brine Blood
        if r(b, "salt_circle"):
            ehp *= 1 + 0.4 * 5 / AB["brine_mend"]["cd"]          # Salt Circle: 40% less while it heals
        if r(b, "blood_tithe"):
            heal += 0.03 * 30                                  # Blood Tithe: about 3% of max HP a second
    if b["cls"] == "sellsword":
        heal += 0.04 * 4                                       # Spoils of War: four kills
        if r(b, "unbroken"):
            heal += 0.15 * 30 / AB["iron_skin"]["cd"]
        if r(b, "thorned_skin"):
            ehp *= 1.1
    for ab, stones in b["stones"].items():
        for st, g in stones:
            if st == "hagstone":
                heal += STONES[st][g] * 30 / max(6.0, AB.get(ab, {"cd": 6})["cd"])
    heal += leech_share * 30
    return ehp + heal * hp


def variant():
    """T130: the Drowned Lord with Press Gang in place of Grasping Deep, against the build as it stands."""
    base = BUILDS["Drowned Lord"]
    t = dict(base["talents"], press_gang=1)
    del t["grasping_deep"]
    BUILDS["_gang"] = dict(base, talents=t)
    for label, name in (("Grasping Deep", "Drowned Lord"), ("Press Gang", "_gang")):
        print("Drowned Lord, %-13s boss %.1f s, pack %.1f s, a floor's twelve %.1f s" %
              (label, fight(name, 1, 200.0, True)[0], fight(name, 6, 12.0, False)[0], fight(name, 12, 12.0, False)[0]))
    del BUILDS["_gang"]


def main():
    md = "--md" in sys.argv
    rows = []
    for name, b in BUILDS.items():
        pts = sum(b["talents"].values())
        assert pts <= POINTS, (name, pts)
        tb, lb, _ = fight(name, 1, 200.0, True)
        tp, lp, _ = fight(name, 6, 12.0, False)
        rows.append(dict(name=name, cls=b["cls"], axis=b["axis"], boss=tb, pack=tp, tough=toughness(name, max(lb, lp)),
                         leech=max(lb, lp)))
    med = {k: math.exp(sum(math.log(x[k]) for x in rows) / len(rows)) for k in ("boss", "pack", "tough")}
    for x in rows:
        x["sb"], x["sp"], x["st"] = med["boss"] / x["boss"], med["pack"] / x["pack"], x["tough"] / med["tough"]
        x["power"] = (x["sb"] * x["sp"] * x["st"]) ** (1 / 3)
    head = ["Build", "Class", "For", "Boss s", "Pack s", "Toughness", "Leech %HP/s", "Power", ""]
    lines = []
    for x in rows:
        same = [y for y in rows if y["cls"] == x["cls"]]
        key = {"boss": "sb", "pack": "sp", "tough": "st"}[x["axis"]]
        leads = all(x[key] >= y[key] for y in same)
        ok = abs(x["power"] - 1) <= 0.15 and leads
        lines.append([x["name"], x["cls"], x["axis"], "%.1f" % x["boss"], "%.1f" % x["pack"], "%.2f" % x["st"],
                      "%.1f" % (100 * x["leech"]), "%.2f" % x["power"],
                      "fair" if ok else "OUT" + ("" if leads else " (doesn't lead its axis)")])
    if md:
        print("| " + " | ".join(head) + " |")
        print("|" + "---|" * len(head))
        for l in lines:
            print("| " + " | ".join(l) + " |")
    else:
        w = [max(len(str(r_[i])) for r_ in [head] + lines) for i in range(len(head))]
        for l in [head] + lines:
            print("  ".join(str(v).ljust(w[i]) for i, v in enumerate(l)))
        variant()


if __name__ == "__main__":
    main()
