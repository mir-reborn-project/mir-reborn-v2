#!/usr/bin/env python3
"""The party's films (tools/tests/party_film.gd) cut for the reviewers (T202).
  python3 tools/party_strips.py <film dir> <film id> <out.png> [--at 472,585] [--from -4] [--count 12] [--step 1] [--box 560x430] [--cols 4]
A row block for each moment (a frame of the game; without --at: the first of each thing done), cut round where it happens, with the time and what began.
  python3 tools/party_strips.py <film dir> <film id> <out.png> --sheet 12      whole screens, evenly over the film
"""
import argparse, json, os
from PIL import Image, ImageDraw, ImageFont


def font(px):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",):
        if os.path.exists(f):
            return ImageFont.truetype(f, px)
    return ImageFont.load_default()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dir"), p.add_argument("film"), p.add_argument("out")
    p.add_argument("--at", default=""), p.add_argument("--from", dest="first", type=int, default=-2), p.add_argument("--count", type=int, default=12)
    p.add_argument("--step", type=int, default=1), p.add_argument("--box", default="560x430"), p.add_argument("--cols", type=int, default=4)
    p.add_argument("--sheet", type=int, default=0), p.add_argument("--zoom", type=float, default=0.8), p.add_argument("--centre", default="")
    a = p.parse_args()
    log = json.load(open(os.path.join(a.dir, a.film + ".json")))
    shots = sorted(int(f[:4]) for f in os.listdir(os.path.join(a.dir, a.film)) if f.endswith(".jpg"))
    pic = lambda n: Image.open(os.path.join(a.dir, a.film, "%04d.jpg" % n)).convert("RGB")
    f = font(15)
    if a.sheet:
        some = [shots[int((i + 0.5) * len(shots) / a.sheet)] for i in range(a.sheet)]
        w, h = [int(v * 0.4) for v in pic(some[0]).size]
        out = Image.new("RGB", (w * a.cols, (h + 20) * -(-len(some) // a.cols)))
        for i, n in enumerate(some):
            x, y = i % a.cols * w, i // a.cols * (h + 20)
            out.paste(pic(n).resize((w, h), Image.LANCZOS), (x, y + 20))
            ImageDraw.Draw(out).text((x + 4, y + 2), "%.1f s" % ((n - 90) / 60), font=f, fill="white")
        out.save(a.out)
        return
    seen, moments = set(), [int(v) for v in a.at.split(",") if v]
    if not moments:
        for e in log["events"]:
            if e[1] != "hero" and e[2] != "lands" and e[2] not in seen:
                seen.add(e[2]), moments.append(e[0])
    bw, bh = [int(v) for v in a.box.split("x")]
    w, h = int(bw * a.zoom), int(bh * a.zoom)
    rows = -(-a.count // a.cols)
    out = Image.new("RGB", (w * a.cols, len(moments) * rows * (h + 20)))
    d = ImageDraw.Draw(out)
    for k, at in enumerate(moments):
        e = min((e for e in log["events"] if len(e) > 3), key=lambda e: abs(e[0] - at))
        c = [int(v) for v in a.centre.split(",")] if a.centre else [(e[3][i] + e[4][i]) // 2 for i in (0, 1)]
        i0 = min(range(len(shots)), key=lambda i: abs(shots[i] - at)) + a.first
        for i in range(a.count):
            n = shots[max(0, min(len(shots) - 1, i0 + i * a.step))]
            im = pic(n)
            x0 = max(0, min(im.width - bw, c[0] - bw // 2)); y0 = max(0, min(im.height - bh, c[1] - 60 - bh // 2))
            x, y = i % a.cols * w, (k * rows + i // a.cols) * (h + 20)
            out.paste(im.crop((x0, y0, x0 + bw, y0 + bh)).resize((w, h), Image.LANCZOS), (x, y + 20))
            began = [" ".join(map(str, q[1:3])) for q in log["events"] if n - log["each"] * a.step < q[0] <= n]
            d.text((x + 4, y + 2), "%.2f s  %s" % ((n - at) / 60, ", ".join(began)), font=f, fill="white")
    out.save(a.out)
    print(a.out, out.size, moments)


main()
