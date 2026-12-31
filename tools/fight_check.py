#!/usr/bin/env python3
"""The Swordmaster's rule (owner request, 2026-12-25): does a fight answer the player?

  FILM_DIR=<dir> godot --headless --path . --fixed-fps 60 -s tools/tests/fight_film.gd     plays the set fights (seconds)
  python3 tools/fight_check.py <dir>              one line a rule
  python3 tools/fight_check.py <dir> --all        every fight of every rule
  python3 tools/fight_check.py <dir> --strip <film id> <out.png>
        the film's frames in order for the agent (.claude/agents/swordmaster.md); needs the pictures (fight_film.gd's top says how)

What a fight should do, and the line for each (times in seconds, at 60 frames a second):
  start   from the tap to the hero moving: 0.1 at most, more feels like lag
  blow    from the tap to the blow landing: 0.4 at most for a one-handed blade, struck towards the foe
  late    from the blade reaching the foe to the blow being counted: 0.05 at most, or the hit seems to come from nowhere
  react   the struck foe moves (a flinch, a push, a stagger) within 0.15 of the blow; a flash or a number alone is not a reaction,
          nor is a jump to another place
  pause   the picture holds for a moment as the blow lands (0.04 to 0.12): it is what gives a blow weight
  heard   the blow's sound comes with it, and different foes and weapons sound different
  spell   an ability hurts the foe when it arrives, not in the frame the hand or the blade starts to move
  warn    a foe's blow is announced 0.3 or more before it lands, and the hero answers it
  bites   from a foe's teeth, claw or blade reaching furthest to the hero being hurt: 0.05 at most either way
  fall    a killed foe starts to fall within 0.1, and its body stays
  same    two classes, or two spells, that play the same movement
Exit code is always 0 (it lists, never fails).
"""
import argparse, json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import motion_check as M

HZ = 60
BITES = ("bite", "slam", "trade", "run", "mob")      # the films in which the hero is the struck one


def load(d):
    return {f.stem: json.loads(f.read_text()) for f in sorted(Path(d).glob("*.json"))}


def first(frames, test, start=0):
    return next((i for i in range(start, len(frames)) if test(i)), None)


def reach(weapon, clip="Attack"):
    """the clip's frame where the blade first gets to a foe on the next tile (96 px on, its near edge), seen side on"""
    F, at = M.frames(weapon, clip, "090")
    tips = [(int(np.nonzero((x[..., 3] > 100).any(0))[0].max()) - at[0]) if (x[..., 3] > 100).any() else -99 for x in F]
    back = next(i for i in range(len(tips)) if tips[i] == min(tips))     # the wind-up's end: from there the blade comes forward
    far = max(tips[back:])
    return next(i for i in range(back, len(tips)) if tips[i] >= 0.9 * far), tips


def bitten(f, hurt):
    """seconds from the foe's clip first reaching out at the hero (three quarters of the way from drawn back to furthest,
    from its sheet) to the hurt; the films' foe stands on his right and faces 270"""
    fr, lead = f["frames"], f["lead"]
    tips, at = {}, None
    for i in range(lead + 1, len(fr)):
        name, x, y = fr[i]["foe"][:3]
        if not name.startswith(("Attack_", "Swing_", "Cut_", "Cast_")):      # (Cast: Vael's slam, T209)
            continue
        if not tips:
            clip, d = name.split("_")
            who = f.get("arms_set") or f["set"]
            F, o = M.frames(who, clip, d)
            tips = [o[0] - int(np.nonzero((q[..., 3] > 100).any(0))[0].min()) for q in F]
            w, h, n, cols = M.SPRITES[f["set"]][name][:4]
            far = tips.index(max(tips))
            back = tips.index(min(tips[:far + 1]))
            need = tips[back] + 0.75 * (tips[far] - tips[back])
        k = y // h * cols + x // w
        if at is None and k >= back and tips[k] >= need:
            at = i
    return None if at is None or hurt is None else (hurt - at) / HZ


def measure(f):
    fr, lead = f["frames"], f["lead"]
    out = {"kind": f["kind"]}
    foe0, hero0 = fr[lead]["foe"], fr[lead]["hero"]
    begun = first(fr, lambda i: fr[i]["hero"][0] != hero0[0], lead + 1)
    hit = first(fr, lambda i: fr[i]["foe_hp"] < fr[lead]["foe_hp"], lead + 1)
    if f["kind"] not in BITES:
        out["start"] = None if begun is None else (begun - lead) / HZ
        out["blow"] = None if hit is None else (hit - lead) / HZ
        if hit is None:
            return out
        rest = lambda i: fr[i]["foe"][3:5] + fr[i]["foe"][7:]
        out["jumps"] = max(np.hypot(*np.subtract(fr[i]["foe"][3:5], fr[i - 1]["foe"][3:5])) for i in range(hit, min(hit + 30, len(fr))) if fr[i]["foe"][0]) > 24
        out["turned"] = begun is not None and f["kind"] != "spell" and not fr[begun]["hero"][0].endswith("_090")      # the films' foe is always on his right
        out["react"] = any(rest(i) != rest(hit - 1) or fr[i]["foe"][0] != fr[hit - 1]["foe"][0] for i in range(hit, min(hit + 10, len(fr))))
        out["flash"] = any(max(fr[i]["foe_col"]) > max(fr[lead]["foe_col"]) + 0.2 for i in range(hit, min(hit + 5, len(fr))))
        held = 1
        while hit + held < len(fr) and fr[hit + held]["hero"][:3] == fr[hit]["hero"][:3]:
            held += 1
        back = 1
        while fr[hit - back]["hero"][:3] == fr[hit]["hero"][:3]:
            back += 1
        out["pause"] = max(0, held + back - 1 - 2) / HZ if fr[hit]["hero"][0].startswith("Attack") else None
        near = [s for i in range(hit - 1, min(hit + 3, len(fr))) for s in fr[i]["heard"]]
        out["heard"] = [s for s in near if s not in ("swing", "cast", "anvil")]
        if f["kind"] in ("strike", "kill") and f["weapon"] and fr[begun]["hero"][0].startswith("Attack"):
            out["late"] = (hit - (begun + 2 * reach(f["weapon"])[0])) / HZ
        if f["kind"] == "kill":
            fall = first(fr, lambda i: fr[i]["foe"][0].startswith("Death"), hit)
            out["fall"] = None if fall is None else (fall - hit) / HZ
            gone = first(fr, lambda i: not fr[i]["foe"][0], hit)
            out["gone"] = None if gone is None else (gone - hit) / HZ
        if f["kind"] == "spell":
            out["clip"] = fr[begun]["hero"][0].split("_")[0] if begun else ""
            out["spell"] = (hit - begun) / HZ if begun else 0
    else:
        wind = first(fr, lambda i: fr[i]["foe"][0] != foe0[0], lead + 1)
        hurt = first(fr, lambda i: fr[i]["hero_hp"] < fr[lead]["hero_hp"], lead + 1)
        out["bites"] = bitten(f, hurt) if f["kind"] in ("bite", "slam") else None
        out["warn"] = None if None in (wind, hurt) else (hurt - wind) / HZ
        # he answers: his recoil, or his picture leaves his place in the middle of the screen (T195: pushed, whatever he is doing)
        off = lambda i: np.subtract(fr[i]["hero"][3:5], fr[i]["cam"]) - np.subtract(hero0[3:5], fr[lead]["cam"])
        out["answers"] = hurt is not None and any(fr[i]["hero"][0].startswith("Hit") or np.hypot(*off(i)) > 6 for i in range(hurt, min(hurt + 6, len(fr))))
        if hurt is not None and f["kind"] == "mob":      # how he is thrown about, px between one frame and the next
            out["shakes"] = [float(np.hypot(*(off(i) - off(i - 1)))) for i in range(hurt, len(fr))]
    return out


def alike(a, b, clip, d="090"):
    """how much two bodies' outlines share, frame for frame (1 = the same picture)"""
    A, _ = M.frames(a, clip, d)
    B, _ = M.frames(b, clip, d)
    if len(A) != len(B):
        return 0
    p, q = A[..., 3] > 128, B[..., 3] > 128
    return float(np.median((p & q).sum((1, 2)) / (p | q).sum((1, 2))))


def report(films, every):
    R = {k: measure(f) for k, f in films.items()}
    print(f"The Swordmaster: {len(R)} set fights")

    def rule(name, rows, shown=6):
        """rows: [film, text, is it out]"""
        out = [r for r in rows if r[2]]
        print(f"{name:7s}{'OUT ' if out else 'PASS'} {len(out)} of {len(rows)}")
        for r in (rows if every else out[:shown]):
            print("     ", r[0], r[1])
    get = lambda key, kinds: [(k, r[key], r) for k, r in R.items() if key in r and r["kind"] in kinds and r[key] is not None]
    blows = ("strike", "kill")
    rule("start", [(k, f"{v:.2f} s", v > 0.1) for k, v, _ in get("start", blows + ("spell",))])
    rule("blow", [(k, f"{v:.2f} s" + (", facing away from the foe" if r["turned"] else ""), v > 0.4 or r["turned"]) for k, v, r in get("blow", blows)])
    rule("late", [(k, f"{v:+.2f} s", abs(v) > 0.05) for k, v, _ in get("late", blows)])
    rule("react", [(k, "jumps to another place" if r["jumps"] else "moves" if v else "only flashes" if r["flash"] else "nothing", not v or r["jumps"]) for k, v, r in get("react", ("strike", "spell"))], 14)
    rule("pause", [(k, f"{v:.2f} s", not 0.04 <= v <= 0.12) for k, v, _ in get("pause", blows)])
    heard = get("heard", ("strike",))
    kinds = {tuple(v) for _, v, _ in heard}
    rule("heard", [(k, "+".join(v) or "silent", not v or len(kinds) < 2) for k, v, _ in heard])
    print("       sounds a blow can make:", ", ".join(sorted({s for _, v, _ in heard for s in v})) or "none")
    rule("spell", [(films[k]["ability"], f"hurts {v:.2f} s after the hand starts", v < 0.1) for k, v, _ in get("spell", ("spell",))])
    rule("warn", [(k, f"{v:.2f} s" + ("" if r["answers"] else ", the hero does not answer"), v < 0.3 or not r["answers"]) for k, v, r in get("warn", BITES)])
    for k, v, _ in get("shakes", ("mob",)):
        print(f"       {k}: he is knocked {sum(x > 8 for x in v)} times and nudged {sum(3 < x <= 8 for x in v)} times in {len(v) / HZ:.1f} s")
    rule("bites", [(k, f"{v:+.2f} s", abs(v) > 0.05) for k, v, _ in get("bites", ("bite", "slam"))], 12)
    rule("fall", [(k, f"{v:.2f} s" + (f", and gone {r['gone']:.2f} s after the blow" if r["gone"] is not None else ""), v > 0.1 or r["gone"] is not None) for k, v, r in get("fall", ("kill",))])
    rows = []
    C = ["hero_sellsword_m_bare", "hero_ashcaller_m_bare", "hero_saltbinder_m_bare"]
    for clip in ("Attack", "Cast", "Run", "Idle"):
        for i in range(3):
            for j in range(i):
                v = alike(C[i], C[j], clip)
                rows.append((f"{clip}: {C[j].split('_')[1]} and {C[i].split('_')[1]}", f"{100 * v:.0f}% the same outline", v > 0.8))
    rule("same", rows, 12)
    clips = {}
    for k, r in R.items():
        if r.get("clip"):
            clips.setdefault(r["clip"], []).append(films[k]["ability"])
    print("       movements the spells share:", "; ".join(f"{c}: {', '.join(v)}" for c, v in clips.items()))
    return R


def strip(d, film, out, late=0, cols=5, count=20, box=(55, 45, 345, 285), z=1.4):
    f = json.loads((Path(d) / f"{film}.json").read_text())
    lead = f["lead"] + (30 if f["kind"] == "crew" else 0)      # past most of the foe's wind-up
    step = 2 if late or f["kind"] in ("strike", "spell", "crew") else 4
    lead += late
    tall = Image.open(sorted((Path(d) / film).glob("*.png"))[0]).height - 330      # fight_film.gd TALLER
    if tall > 0:
        box = (box[0], 10, box[2], box[3] + tall)
    w, h = int((box[2] - box[0]) * z), int((box[3] - box[1]) * z)
    sheet = Image.new("RGB", (cols * (w + 6), ((count + cols - 1) // cols) * (h + 6)), (20, 20, 20))
    for k in range(count):
        i = lead + k * step
        p = Path(d) / film / f"{i:03d}.png"
        if not p.exists():
            break
        c = Image.open(p).convert("RGB").crop(box).resize((w, h), Image.LANCZOS)
        c = Image.fromarray(np.clip(np.asarray(c, np.float32) * 1.35, 0, 255).astype(np.uint8))
        dr = ImageDraw.Draw(c)
        heard = [s for j in range(i - step + 1, i + 1) for s in f["frames"][j]["heard"] if s != "anvil"]
        dr.rectangle([0, 0, w, 17], fill=(20, 20, 20))
        dr.text((5, 2), f"{k + 1}   {(i - lead) / HZ:.2f} s" + (f"   heard: {', '.join(heard)}" if heard else ""), fill=(255, 255, 255), font_size=13)
        sheet.paste(c, ((k % cols) * (w + 6) + 3, (k // cols) * (h + 6) + 3))
    sheet.save(out)
    return sheet.size


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dir"), p.add_argument("--all", action="store_true"), p.add_argument("--strip", nargs=2, metavar=("FILM", "OUT"))
    p.add_argument("--late", type=int, default=0, help="with --strip: start so many frames in and show every other one (28: a bite as the hero takes it)")
    a = p.parse_args()
    if a.strip:
        print(a.strip[1], strip(a.dir, *a.strip, a.late))
    else:
        report({k: f for k, f in load(a.dir).items() if f["kind"] != "crew"}, a.all)      # the crew's are to look at: no blow of the hero's
