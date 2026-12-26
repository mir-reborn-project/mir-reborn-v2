#!/usr/bin/env python3
"""Packs every character's animations into compact sprite sheets for the game.

Sources:
  fox.zip                        the hand-made fox pack (16 directions)
  tools/.cache/chars_raw/<set>/  strips rendered by tools/render_chars.py

For each set, only the 8 directions and the animations the game plays are kept.
Each animation+direction is cropped to the smallest box that holds all its
frames (so frames stay aligned), and laid out in a grid at most MAX_W wide
(old phones can't use textures wider than 4096 px). Where the feet are in each
frame is measured (hand-made packs) or known (renders), and written with the
layout to data/sprites.gd, which main.gd reads.

    python3 tools/pack_sprites.py

Output: sprites/<set>/<Anim>_<dir>.png and data/sprites.gd. Sets with no raw
renders in the cache keep their committed sheets, so you only need to re-render
the characters you changed.
"""
import io
import json
import math
import os
import zipfile

import numpy as np
from PIL import Image, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
RAW = os.path.join(HERE, ".cache", "chars_raw")
OUT = os.path.join(ROOT, "sprites")
DATA = os.path.join(ROOT, "data", "sprites.gd")
MAX_W = 2048
DIRS = ["%03d" % d for d in range(0, 360, 45)]

# hand-made packs: zip, frame size, file name pattern, game anim -> pack anim
PACKS = {
    "fox": ("fox.zip", 256, "{a}/{a}_Body_{d}.png",
            {"Idle": "Idle", "Run": "Run", "Attack": "Attack", "Death": "Death", "Appear": "Appear", "Hit": "Hit"}),
}
# (set, clip): the pack's frames the game plays. The fox's Hit ducks for five before he is thrown back; the game holds the
# first frame with the blow, so it starts where he is thrown (2026-12-26, tools/flinch.py). It ends with his tails low, and
# they stand in Idle: so many frames more melt the one into the other
SPAN = {("fox", "Hit"): (5, 15, 3)}


def frames_of(sheet, fs):
    cols, rows = sheet.width // fs, sheet.height // fs
    return [sheet.crop((c * fs, r * fs, (c + 1) * fs, (r + 1) * fs)) for r in range(rows) for c in range(cols)]


def measure_feet(frames, death):
    """Feet row per frame, the way the old build step did it: the median bottom
    of the body for normal animations; for deaths, an anchor that slides up the
    body as it falls, so the corpse doesn't drift."""
    tops, bots = [], []
    for f in frames:
        box = Image.fromarray((np.asarray(f.getchannel("A")) > 40).astype(np.uint8) * 255).getbbox()
        if box:
            tops.append(box[1])
            bots.append(box[3] - 1)
        else:
            tops.append(tops[-1] if tops else 0)
            bots.append(bots[-1] if bots else 0)
    if not death:
        m = sorted(bots)[len(bots) // 2]
        return [m] * len(frames)
    heights = [b - t for b, t in zip(bots, tops)]
    span = heights[0] - heights[-1]
    out = []
    for b, h in zip(bots, heights):
        k = 0.5 * min(1.0, max(0.0, (heights[0] - h) / span)) if span > 10 else 0.0
        out.append(int(round(b - k * h)))
    return out


def pack(set_id, anim, d, frames, feet, fs, full=False):
    """Crop to the union box, grid it, save; returns the layout entry. A `full` set (T138: rendered at 2x) keeps its
    colours; the rest are cut to 256."""
    union = None
    for f in frames:
        box = f.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
        if box:
            union = box if union is None else (min(union[0], box[0]), min(union[1], box[1]), max(union[2], box[2]), max(union[3], box[3]))
    if union is None:
        union = (0, 0, 1, 1)
    x0, y0 = max(0, union[0] - 1), max(0, union[1] - 1)
    x1, y1 = min(fs, union[2] + 1), min(fs, union[3] + 1)
    w, h = x1 - x0, y1 - y0
    n = len(frames)
    cols = max(1, min(n, MAX_W // w))
    rows = math.ceil(n / cols)
    sheet = Image.new("RGBA", (cols * w, rows * h))
    for i, f in enumerate(frames):
        sheet.paste(f.crop((x0, y0, x1, y1)), ((i % cols) * w, (i // cols) * h))
    os.makedirs(os.path.join(OUT, set_id), exist_ok=True)
    if not full:
        sheet = sheet.quantize(256, method=Image.Quantize.FASTOCTREE)
    sheet.save(os.path.join(OUT, set_id, "%s_%s.png" % (anim, d)), optimize=True)
    oy = [y0 - ft for ft in feet]
    # [frame w, frame h, frame count, columns, x offset from the feet, y offset(s) from the feet]
    return [w, h, n, cols, x0 - fs // 2, oy[0] if len(set(oy)) == 1 else oy]


def previous_layout():
    """Layouts already in data/sprites.gd: sets whose raw renders are not in the
    cache keep their committed sheets instead of being dropped."""
    if not os.path.exists(DATA):
        return {}
    text = open(DATA).read()
    return json.loads(text[text.index("SPRITES :=") + len("SPRITES :="):].strip())     # T155: with or without the space


def main():
    layout = previous_layout()
    for set_id, (zname, fs, pattern, anims) in PACKS.items():
        z = zipfile.ZipFile(os.path.join(ROOT, zname))
        names = set(z.namelist())
        layout[set_id] = {}
        for game_anim, pack_anim in anims.items():
            for d in DIRS:
                fname = pattern.format(a=pack_anim, d=d)
                if fname not in names and d == "000":
                    fname = pattern.format(a=pack_anim, d="0")      # the fox pack names it "0"
                sheet = Image.open(io.BytesIO(z.read(fname))).convert("RGBA")
                frames = frames_of(sheet, fs)
                feet = measure_feet(frames, game_anim == "Death")
                if (set_id, game_anim) in SPAN:
                    a, b, melt = SPAN[(set_id, game_anim)]
                    stand = frames_of(Image.open(io.BytesIO(z.read(fname.replace(pack_anim, anims["Idle"])))).convert("RGBA"), fs)
                    to = ImageChops.offset(stand[0], 0, feet[b] - measure_feet(stand, False)[0])
                    frames = frames[a:b] + [Image.blend(frames[min(b + i, len(frames) - 1)].convert("RGBa"), to.convert("RGBa"),
                                                        (i + 1) / (melt + 1)).convert("RGBA") for i in range(melt)]
                    feet = feet[a:a + 1] * len(frames)
                layout[set_id]["%s_%s" % (game_anim, d)] = pack(set_id, game_anim, d, frames, feet, fs)
        print(set_id, len(layout[set_id]), "sheets", flush=True)
    for set_id in sorted(os.listdir(RAW)) if os.path.isdir(RAW) else []:
        meta = json.load(open(os.path.join(RAW, set_id, "meta.json")))
        fs, feet = meta["frame"], meta["feet"]
        layout.setdefault(set_id, {})       # T131: a raw set may hold one new clip (ANIM_ONLY); the set's others stay
        for f in sorted(os.listdir(os.path.join(RAW, set_id))):
            if not f.endswith(".png"):
                continue
            anim, _, d = f[:-4].split("_")          # <Anim>_Body_<dir>.png
            strip = Image.open(os.path.join(RAW, set_id, f)).convert("RGBA")
            size, at = meta.get("clips", {}).get(anim, (fs, feet))      # a clip may have a frame size of its own (the swing)
            frames = frames_of(strip, size)
            layout[set_id]["%s_%s" % (anim, d)] = pack(set_id, anim, d, frames, [at] * len(frames), size, meta.get("full", False))
        print(set_id, len(layout[set_id]), "sheets", flush=True)
    with open(DATA, "w") as fh:
        fh.write("# Generated by tools/pack_sprites.py: sprite sheet layouts.\n")
        fh.write("# SPRITES[set][\"<Anim>_<dir>\"] = [frame w, frame h, frame count, columns,\n")
        fh.write("#   x offset of the frame's top-left from the feet, y offset (one value, or one per frame)]\n")
        fh.write("const SPRITES := " + json.dumps(layout, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
