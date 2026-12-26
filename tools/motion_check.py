#!/usr/bin/env python3
"""The Dancing Master's rule (owner request, 2026-12-25): do the figures move like living things?

  python3 tools/motion_check.py                      every set that fights or runs, one line a rule
  python3 tools/motion_check.py skeleton hero_...    only those sets
  python3 tools/motion_check.py --all                every figure of every rule, not just the worst five
  python3 tools/motion_check.py --strip <set> <clip> <out.png> [--dir 090] [--over <set>]
        the clip's frames in order at 2x for the agent (.claude/agents/dancing-master.md); a run's ground marks move past at the
        game's speed, so a planted foot must keep to its mark

It reads the packed sheets (sprites/, data/sprites.gd) and the game's speeds (main.gd, data/monster_types.gd), never the game. Rules:
  slide   the speed of a planted foot against the ground's under it: 100% stays put, 50% skates half a step
  jump    a loop's last frame to its first, against its usual step from frame to frame (1 = no seam)
  chop    pictures a second: under 15 reads as steps, not movement
  still   how much of the standing figure ever changes while it stands (a dead stand reads as a statue)
  snap    from standing to the first frame of the blow, in the blow's own usual steps: the game has no frames between
  loose   a piece of the body floating apart from it (a hand off its sleeve), by the share of the clip's frames it shows in
  missing a clip a fighter has none of: no flinch when struck, no start or stop of a run
Exit code is always 0 (it lists, never fails).
"""
import argparse, json, re
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
LIMITS = {"slide": (80, 125), "jump": 1.8, "chop": 15, "still": 10, "snap": 3.0}


def number(name, text):
    return float(re.search(rf"^const {name} := ([\d.]+)", text, re.M)[1])


MAIN = (ROOT / "main.gd").read_text()
TYPES = (ROOT / "data/monster_types.gd").read_text()
SPRITES = json.JSONDecoder().raw_decode((lambda t: t[t.index(":= {") + 3:])((ROOT / "data/sprites.gd").read_text()))[0]
FPS = {"Idle": number("IDLE_FPS", MAIN), "Run": number("RUN_FPS", MAIN), "Attack": number("ATTACK_FPS", MAIN), "Swing": number("ATTACK_FPS", MAIN), "Cut": number("ATTACK_FPS", MAIN),
       "Death": number("DEATH_FPS", MAIN), "Cast": number("CAST_FPS", MAIN), "Hit": number("HIT_FPS", MAIN), "Appear": number("APPEAR_FPS", MAIN)}
HERO_RUN = number("HERO_RUN_FPS", MAIN)
FLINCH = number("FLINCH_FPS", MAIN)


def fps_of(s, c, other=15):
    """How fast set s plays clip c: the hero runs, and a foe is struck (tools/flinch.py), at a speed of its own."""
    hero = s.startswith("hero")
    return HERO_RUN if c == "Run" and hero else FLINCH if c == "Hit" and not hero else FPS.get(c, other)
STEP = number("STEP_TIME", MAIN)


def monsters():
    """set -> [name, seconds a tile, scale] of the first monster that wears it"""
    out = {}
    for b in re.split(r'\n\t"(?=\w+": \{)', TYPES[TYPES.index("const TYPES"):])[1:]:
        kind = b[:b.index('"')]
        s, mv, sc = re.search(r'"set": "(\w+)"', b), re.search(r'"move": ([\d.]+)', b), re.search(r'"scale": ([\d.]+)', b)
        out.setdefault(s[1] if s else "fox", [re.search(r'"name": "([^"]+)"', b)[1], float(mv[1]), float(sc[1]), kind])
    return out


MONSTERS = monsters()


def frames(set_id, clip, d):
    """the clip's frames as premultiplied RGBA floats on one canvas, the feet at the same place; and that place"""
    m = SPRITES[set_id].get(f"{clip}_{d}")
    if m is None:
        return None, None
    w, h, n, cols, ox, oy = m
    sheet = Image.open(ROOT / f"sprites/{set_id}/{clip}_{d}.png").convert("RGBA")
    W, H, cx, cy = 360, 360, 180, 250
    out = np.zeros((n, H, W, 4), np.float32)
    for f in range(n):
        c = Image.new("RGBA", (W, H))
        c.paste(sheet.crop(((f % cols) * w, (f // cols) * h, (f % cols + 1) * w, (f // cols + 1) * h)), (cx + ox, cy + (oy[f] if isinstance(oy, list) else oy)))
        a = np.asarray(c, np.float32)
        out[f] = a
        out[f, ..., :3] *= a[..., 3:] / 255
    return out, (cx, cy)


def ground_speed(set_id):
    """px a second across the screen, running to screen-right (a grid diagonal: 96 px in 1.41 steps), before the figure's own scale"""
    if set_id.startswith("hero"):
        return 96 / (STEP * 2 ** 0.5), HERO_RUN
    if set_id in MONSTERS:
        _, mv, sc, _ = MONSTERS[set_id]
        return 96 / (mv * 2 ** 0.5) / sc, FPS["Run"]
    return None, None


def slide(set_id):
    v, fps = ground_speed(set_id)
    if v is None:
        return None
    got = []
    for d, sign in (("090", -1), ("270", 1)):
        F, at = frames(set_id, "Run", d)
        if F is None:
            continue
        a = F[..., 3] > 128
        low = max(int(np.nonzero(x.any(1))[0].max()) for x in a)
        band = a[:, low - 3:low + 1].any(1)          # the columns that touch the ground, frame by frame
        n = len(F)
        for i in range(n):
            p, q = band[i], band[(i + 1) % n]
            if p.sum() < 4 or q.sum() < 4:
                continue
            # each patch of ground contact and where it went by the next frame
            for lo, hi in runs(p):
                if hi - lo < 4:
                    continue
                best = None
                for lo2, hi2 in runs(q):
                    if hi2 - lo2 < 4:
                        continue
                    s = ((lo2 + hi2) - (lo + hi)) / 2 * sign
                    if best is None or abs(s - v / fps) < abs(best - v / fps):
                        best = s
                if best is not None and best > -v / fps:
                    got.append(best * fps / v)
    return 100 * float(np.median(got)) if len(got) > 3 else None


def runs(row):
    e = np.flatnonzero(np.diff(np.concatenate([[0], row.astype(np.int8), [0]])))
    return [(int(e[i]), int(e[i + 1])) for i in range(0, len(e), 2)]


def steps(F):
    """how far each frame is from the one before it (the loop's seam first)"""
    return np.array([np.abs(F[i] - F[i - 1]).sum() for i in range(len(F))]) / 255


def jump(set_id, clip):
    worst = 0
    for d in ("090", "180"):
        F, _ = frames(set_id, clip, d)
        if F is not None and len(F) > 3:
            s = steps(F)
            worst = max(worst, s[0] / max(np.median(s[1:]), 1))
    return worst


def still(set_id):
    F, _ = frames(set_id, "Idle", "180")
    if F is None:
        return None
    seen = F[..., 3].max(0) > 128
    moved = (F.max(0) - F.min(0)).max(-1) > 40
    return 100 * (moved & seen).sum() / seen.sum()


def snap(set_id, clip):
    A, _ = frames(set_id, clip, "090")
    I, _ = frames(set_id, "Idle", "090")
    if A is None or I is None:
        return None
    usual = np.median(steps(A)[1:])
    return min(np.abs(A[0] - x).sum() / 255 for x in I) / max(usual, 1)


def name(s):
    return f"{s} ({MONSTERS[s][0]})" if s in MONSTERS else s


def loose(set_id):
    """the biggest piece floating apart from the body (a hand off its sleeve): share of the body, frames it is in, of how many, the clip"""
    got = {}
    for key in SPRITES[set_id]:
        clip, d = key.rsplit("_", 1)
        F, _ = frames(set_id, clip, d)
        for x in F:
            a = np.pad(x[..., 3] > 60, 1)
            # pieces of a row joined to the pieces above them, corner to corner too
            up, parent, area = [], [], []

            def root(i):
                while parent[i] != i:
                    i = parent[i]
                return i
            for row in a:
                now = []
                for lo, hi in runs(row):
                    i = len(parent)
                    parent.append(i), area.append(hi - lo)
                    for lo2, hi2, j in up:
                        if lo2 <= hi and lo <= hi2:
                            p, q = root(i), root(j)
                            if p != q:
                                parent[q] = p
                                area[p] += area[q]
                    now.append((lo, hi, i))
                up = now
            tops = sorted((area[i] for i in range(len(parent)) if parent[i] == i), reverse=True)
            g = got.setdefault(clip, [0, 0, 0])
            g[2] += 1
            if len(tops) > 1 and tops[1] > 0.012 * tops[0]:
                g[0], g[1] = max(g[0], tops[1] / tops[0]), g[1] + 1
    return got


def check(sets, every):
    rows = {k: [] for k in ("slide", "jump", "chop", "still", "snap", "loose", "missing")}
    with Pool() as pool:
        apart = dict(zip(sets, pool.map(loose, sets, 1)))
    for s in sets:
        clips = {k.rsplit("_", 1)[0] for k in SPRITES[s]}
        fighter = s in MONSTERS or s.startswith("hero_")
        if "Run" in clips:
            v = slide(s)
            if v is not None:
                rows["slide"].append((abs(v - 100), v, name(s), "%.0f%%", not LIMITS["slide"][0] <= v <= LIMITS["slide"][1]))
        for c in ("Idle", "Run", "Walk", "Eat"):
            if c in clips:
                v = jump(s, c)
                rows["jump"].append((v, v, f"{name(s)} {c}", "%.1f", v > LIMITS["jump"]))
        for c in sorted(clips & set(FPS)):
            v = fps_of(s, c)
            F, _ = frames(s, c, "090")
            if F is not None and len(F) > 3:      # a picture shown twice is not a new one
                v *= float((steps(F) > 0.002 * F[0].sum() / 255 / 4).mean())
            rows["chop"].append((-v, v, f"{name(s)} {c}", "%.0f a second", v < LIMITS["chop"]))
        if "Idle" in clips:
            v = still(s)
            rows["still"].append((-v, v, name(s), "%.0f%%", v < LIMITS["still"]))
        for c in ("Attack", "Cast", "Hit"):
            if c in clips and fighter:
                v = snap(s, c)
                if v is not None:
                    rows["snap"].append((v, v, f"{name(s)} {c}", "%.1f", v > LIMITS["snap"]))
        for c, (big, n, of) in apart[s].items():
            if n:
                rows["loose"].append((n / of, 100 * n / of, f"{name(s)} {c}", "%.0f%% of its frames", n / of > 0.05))
        if fighter:
            for c, why in (("Hit", "no flinch"), ("Start", "no start or stop of a run")):
                rows["missing"].append((c not in clips, c not in clips, f"{name(s)}: {why}", "", c not in clips))
    print(f"The Dancing Master: {len(sets)} figures")
    for k, r in rows.items():
        out = [x for x in sorted(r, key=lambda x: -x[0]) if x[4]]
        if not r:
            continue
        print(f"{k:8s}{'OUT ' if out else 'PASS'} {len(out)} of {len(r)}")
        for x in (sorted(r, key=lambda x: -x[0]) if every else out[:5]):
            print("    ", x[2], (x[3] % x[1]) if x[3] else "")
    return rows


def strip(F, at, out, fps, v=None, marks=None, cols=6, again=2, z=2, over=None, loop=True):
    """the frames in order, z times their size, on plain ground: `v` px a second of ground going by (a run), or marks that stay"""
    n = len(F)
    a = F[..., 3] > 40
    ys, xs = np.nonzero(a.any(0))
    x0, x1, y0, y1 = xs.min() - 8, xs.max() + 9, ys.min() - 6, max(ys.max(), at[1]) + 16
    w, h = int(x1 - x0), int(y1 - y0)
    total = n + (again if loop else 0)
    sheet = Image.new("RGB", (cols * (w * z + 6), ((total + cols - 1) // cols) * (h * z + 6)), (20, 20, 20))
    foot = int(max(np.nonzero(x.any(1))[0].max() for x in a)) if v else at[1]
    for i in range(total):
        c = Image.new("RGB", (w, h), (92, 86, 76))
        dr = ImageDraw.Draw(c)
        gy = foot - y0 + 1
        dr.rectangle([0, gy, w, h], fill=(70, 64, 56))
        off = (i / fps * v) if v else 0
        k0 = int(np.floor(off / 24)) - 2
        for k in range(k0, k0 + w // 24 + 5):
            x = k * 24 - off
            dr.line([x, gy, x, gy + 5], fill=(230, 210, 120))
        f = F[i % n]
        rgb, al = f[y0:y1, x0:x1, :3], f[y0:y1, x0:x1, 3:] / 255
        c = Image.fromarray(np.clip(rgb * 1.15 + np.asarray(c, np.float32) * (1 - al), 0, 255).astype(np.uint8)).resize((w * z, h * z), Image.LANCZOS)
        dr = ImageDraw.Draw(c)
        for k in range(k0, k0 + w // 24 + 5):
            dr.text(((k * 24 - off) * z - 4, (gy + 6) * z), chr(65 + k % 26), fill=(230, 210, 120))
        dr.text((3, 2), f"{i % n + 1}{' again' if i >= n else ''}   {i / fps:.2f} s", fill=(255, 255, 255))
        sheet.paste(c, ((i % cols) * (w * z + 6) + 3, (i // cols) * (h * z + 6) + 3))
    sheet.save(out)
    return sheet.size


def clip_frames(set_id, clip, d, over=None):
    F, at = frames(set_id, clip, d)
    if over:
        O, _ = frames(over, clip, d)
        F = O + F * (1 - O[..., 3:] / 255)
    return F, at


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("sets", nargs="*"), p.add_argument("--all", action="store_true")
    p.add_argument("--strip", nargs=3, metavar=("SET", "CLIP", "OUT")), p.add_argument("--dir", default="090"), p.add_argument("--over")
    a = p.parse_args()
    if a.strip:
        s, c, out = a.strip
        F, at = clip_frames(s, c, a.dir, a.over)
        v, fps = ground_speed(s) if c == "Run" else (None, fps_of(s, c))
        print(out, strip(F, at, out, fps, v if a.dir == "090" else None, loop=c in ("Run", "Idle", "Walk", "Eat")))
    else:
        want = a.sets or [s for s in SPRITES if s in MONSTERS or s in ("hero_sellsword_m_bare", "hero_ashcaller_f_bare", "hero_saltbinder_m_bare", "boar", "hare", "hind", "stag")]
        check(want, a.all)
