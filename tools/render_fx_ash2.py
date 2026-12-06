"""Ashcaller two (owner, 2026-12-06): two sessions made T118's draft 4 at once, and the owner asked to "render it but
make it viewable via the dev window so I can test which version came out best. This can be ashcaller two". This is
one session's draft 4, kept apart from the other's so the game can switch between them (Dev menu -> Hero ->
"Ashcaller two"; `fx_ash2.gd`). Its slots go to fx/ash2/: Flashfire's wave rendered whole (`fx_fire_band`: 10 frames
from the game's camera), the pillar wide with a white core and a rounded cap (`fx_pillar`), and the rest of the
Ashcaller's strips from render_fx.py's own builders (T118's draft 3, as merged in PR #192).
    python3 tools/render_fx_ash2.py [--only <slots>] [--sheet out.png] [--samples 32]
Whichever version the owner does not keep is deleted, this file with it."""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_fx as R  # noqa: E402
from render_fx import FIRE, PX_PER_M, as_fire, fire_domain, fire_mat, fnoise, np, radial, render, scene  # noqa: E402

R.OUT = os.path.join(HERE, "..", "fx", "ash2")


def fx_pillar(samples):
    """Flashfire's pillar: a straight, thick column of fire falling (its grain streaming down), a white-hot core,
    dissolving at the top; 4 frames of 64 x 256 seen level (fx.gd stretches it from above the head to the feet)."""
    frames = []
    top, bot = 128 / PX_PER_M, -128 / PX_PER_M
    for k in range(4):
        q = k / 4

        def field(nt, M, p, x, y, z, q=q):   # draft 4: a wide, smooth beam, white at its heart (the mock-up's)
            n1 = fnoise(nt, p, 2.6, 4.1 + q * 0.8, (0, 0, q * 1.8), 0.22, 4.0)
            n2 = fnoise(nt, p, 6.5, 8.3 + q * 1.1, (0, 0, q * 2.6), 0.3, 5.0, 0.4)
            cap = M("ADD", M("MULTIPLY", M("SQRT", M("MULTIPLY", M("SUBTRACT", top - 0.05, z), 1 / 0.5, clamp=True)), 0.44), 0.005)
            r = M("ADD", M("DIVIDE", radial(M, x, y), cap), M("MULTIPLY", M("SUBTRACT", n1, 0.5), 0.35))   # a rounded cap
            f = M("ADD", M("SUBTRACT", 1.0, r), M("MULTIPLY", M("SUBTRACT", n2, 0.5), 0.5))
            f = M("MULTIPLY", f, M("ADD", M("MULTIPLY", M("POWER", n2, 2.0), 0.6), 0.8))   # faint streaks down it
            ends = M("MINIMUM", M("MULTIPLY", M("SUBTRACT", z, bot), 6.0), 1.0)
            core = M("SUBTRACT", 1.0, M("DIVIDE", radial(M, x, y), M("MULTIPLY", cap, 0.64)), clamp=True)
            base = M("ADD", M("MULTIPLY", M("SUBTRACT", 1.0, M("DIVIDE", M("SUBTRACT", z, bot), 0.8), clamp=True), 0.5), 1.0)
            ends = M("MULTIPLY", ends, M("MULTIPLY", M("SUBTRACT", 0.5, M("ABSOLUTE", x)), 7.0, clamp=True))
            heat = M("ADD", M("MINIMUM", M("MULTIPLY", f, 0.95), 1.0), M("MULTIPLY", core, 0.9))
            return M("MULTIPLY", M("MULTIPLY", heat, base), M("MAXIMUM", ends, 0.0))
        sc = scene(64, 256, "front", light=True, samples=samples, denoise=False)
        fire_domain(fire_mat("pillar", field, 6.0), (0.5, 0.5, 2.0), (0, 0, 0), metres=True)
        frames.append(render(sc, "pillar_%d" % k))
    return as_fire(frames, 0.99)


WAVE_R = 3.5 * 68 / PX_PER_M      # the wave's reach in the power move, 3.5 tiles (fx.gd TX = 68 px); fx.gd scales it to R
WAVE_K = 0.55                     # stored at 0.55 of real size: fx.gd draws it at R / 3.5 / 0.55
WAVE_W, WAVE_H, WAVE_Y = 320, 248, 140   # a frame, and the ring's middle in it


def wave_stages():
    """(crest radius, band depth, crest height, life) for each frame: it rolls out over 7 frames, a mass of fire round
    the hero at first, then a band a third of the radius deep, the crest lower the further it runs; then it dies back
    over 3 (EFFECTS.md 5c)."""
    out = []
    for k in range(7):
        t = k / 6
        rc = WAVE_R * (0.18 + 0.82 * (1 - (1 - t) ** 2))
        out.append((rc, rc * (1.0 - 0.62 * t), 1.5 - 0.55 * t, 1.0))   # filled round the hero at first
    for dk, hk, lf in ((0.9, 0.7, 0.85), (0.75, 0.45, 0.6), (0.6, 0.25, 0.35)):
        out.append((WAVE_R, WAVE_R * 0.35 * dk, 0.95 * hk, lf))
    return out


def wave_frame(k, stage, samples):
    """One frame of the wave: flames in columns over the band (a column's height from 2D noise, so heights vary along
    the crest and gaps open between tongues), tallest at the crest, its lip curling out, turbulence rising through
    them; the crest's foot white-hot on the floor; embers left on the scorched middle."""
    rc, depth, hc, lf = stage
    q = k / 9

    def field(nt, M, p, x, y, z):
        r = radial(M, x, y)
        nw = fnoise(nt, p, 0.9, 21.0 + q * 0.4, (0, 0, 0), 0.0, 2.0)          # the band wanders: no even hoop
        rr = M("SUBTRACT", M("ADD", r, M("MULTIPLY", M("SUBTRACT", nw, 0.5), 0.7)), M("MULTIPLY", z, 0.4))   # the lip leans out
        s = M("DIVIDE", M("SUBTRACT", rr, rc - depth), depth)              # 0 the band's inner edge, 1 the crest
        sc = M("MINIMUM", M("MAXIMUM", s, 0.0), 1.0)
        cols = fnoise(nt, p, 2.2, 2.0 + q * 0.7, (0, 0, 0), 0.0, 2.0, 0.5)   # tongues: 2D, a column's height
        tall = M("MULTIPLY", M("SUBTRACT", cols, 0.36), 1 / 0.34, clamp=True)
        cols3 = fnoise(nt, p, 1.1, 31.0 + q * 0.5, (0, 0, 0), 0.0, 2.0, 0.5)
        big = M("MULTIPLY", M("SUBTRACT", cols3, 0.64), 1 / 0.1, clamp=True)   # a few tongues twice the rest
        h = M("MULTIPLY", M("ADD", M("MULTIPLY", M("POWER", sc, 1.6), 0.85), 0.12),
              M("ADD", M("ADD", M("MULTIPLY", tall, 0.9), M("MULTIPLY", big, 1.1)), 0.4))   # over a curtain: no gaps to the floor
        h = M("MAXIMUM", M("MULTIPLY", M("MULTIPLY", h, hc), M("MULTIPLY", M("SUBTRACT", 1.05, s), 1 / 0.07, clamp=True)), 0.01)
        zh = M("DIVIDE", z, h)
        n2 = fnoise(nt, p, 5.0, 7.1 + q * 2.0, (0, 0, -q * 5.0), 0.55, 5.0, 0.55)
        n1 = fnoise(nt, p, 1.6, 3.3 + q * 1.5, (0, 0, -q * 3.0), 0.5, 3.0)
        f = M("ADD", M("SUBTRACT", 1.0, zh), M("MULTIPLY", M("SUBTRACT", n2, 0.5), M("ADD", M("MULTIPLY", zh, 2.2), 0.3)))
        f = M("ADD", f, M("MULTIPLY", M("SUBTRACT", n1, 0.5), 0.5))
        heat = M("MULTIPLY", M("MINIMUM", M("MAXIMUM", f, 0.0), 1.0), M("ADD", M("MULTIPLY", M("POWER", sc, 1.5), 0.6), 0.4))
        heat = M("MULTIPLY", heat, M("MULTIPLY", M("GREATER_THAN", s, 0.0), M("LESS_THAN", s, 1.05)))
        foot = M("MULTIPLY", M("EXPONENT", M("MULTIPLY", M("POWER", M("DIVIDE", M("SUBTRACT", s, 0.88), 0.18), 2.0), -1.0)),
                 M("SUBTRACT", 1.0, M("DIVIDE", z, 0.3), clamp=True))      # white-hot where the crest is thick, soft,
        foot = M("MULTIPLY", foot, M("ADD", M("MULTIPLY", M("SUBTRACT", n1, 0.5), 1.6), 0.75))   # and broken: no line
        cols2 = fnoise(nt, p, 3.6, 5.0 + q * 0.9, (0, 0, 0), 0.0, 2.0, 0.5)   # small flames all through the band,
        dense = M("MULTIPLY", M("ADD", s, 0.35), 1 / 0.75, clamp=True)        # sparser toward the scorched middle
        small = M("MULTIPLY", M("SUBTRACT", cols2, M("SUBTRACT", 0.72, M("MULTIPLY", dense, 0.22))), 1 / 0.2, clamp=True)
        h2 = M("MAXIMUM", M("MULTIPLY", M("MULTIPLY", small, dense), 0.6 * hc), 0.01)
        f2 = M("ADD", M("SUBTRACT", 1.0, M("DIVIDE", z, h2)), M("MULTIPLY", M("SUBTRACT", n2, 0.5), 0.6))
        f2 = M("MULTIPLY", M("MINIMUM", M("MAXIMUM", f2, 0.0), 1.0), M("MULTIPLY", M("LESS_THAN", s, 1.0), 1.1))
        inside = M("LESS_THAN", rr, rc)
        heat = M("MAXIMUM", heat, M("MULTIPLY", f2, inside))
        heat = M("MAXIMUM", heat, M("MULTIPLY", foot, 1.45 * lf * lf))    # past 1: white, brighter; gone as it dies
        cl = fnoise(nt, p, 2.0, 41.0, (0, 0, 0), 0.0, 2.0, 0.5)               # dying, it breaks into clumps
        heat = M("MULTIPLY", heat, M("MULTIPLY", M("SUBTRACT", cl, 0.2 + (1 - lf) * 0.6), 1 / 0.18, clamp=True))
        # the scorched middle: embers thinning toward the centre, sparks over them, a dull red glow on the floor
        out_r = M("DIVIDE", r, rc)
        n4 = fnoise(nt, p, 5.0, 11.0 + q, (0, 0, 0), 0.0, 1.0)
        thr = M("ADD", M("MULTIPLY", M("SUBTRACT", 1.0, out_r, clamp=True), 0.16), 0.6 - (1 - lf) * 0.12)
        ember = M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", n4, thr), 8.0, clamp=True),
                  M("SUBTRACT", 1.0, M("DIVIDE", z, 0.07), clamp=True))
        n5 = fnoise(nt, p, 7.0, 13.0 + q * 3.0, (0, 0, -q * 2.0), 1.0, 1.0)
        spark = M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", n5, 0.74), 1 / 0.05, clamp=True),
                  M("SUBTRACT", 1.0, M("DIVIDE", z, 0.7), clamp=True))
        bed = M("MULTIPLY", M("MULTIPLY", M("POWER", M("MINIMUM", out_r, 1.0), 2.0), 0.42 * lf * lf),
                M("SUBTRACT", 1.0, M("DIVIDE", z, 0.12), clamp=True))
        bed = M("MULTIPLY", bed, inside)
        # thin, so their heat goes past 1 to be seen at all: fire_by_brightness gives them their colour after
        mid = M("MAXIMUM", M("MAXIMUM", M("MULTIPLY", ember, 3.2), M("MULTIPLY", spark, M("MULTIPLY", out_r, 2.2))), bed)
        heat = M("MAXIMUM", heat, M("MULTIPLY", mid, M("LESS_THAN", r, rc)))
        return M("MULTIPLY", M("MULTIPLY", heat, lf), M("MULTIPLY", z, 60.0, clamp=True))
    sc = scene(WAVE_W, WAVE_H, "game", light=True, samples=samples, denoise=False)
    sc.camera.data.ortho_scale = max(WAVE_W, WAVE_H) / (PX_PER_M * WAVE_K)
    sc.camera.data.shift_y = (WAVE_Y - WAVE_H / 2) / max(WAVE_W, WAVE_H)
    fire_domain(fire_mat("wave", field, 1.2), (WAVE_R + 1.0, WAVE_R + 1.0, 1.2), (0, 0, 0), metres=True)
    return render(sc, "wave_%d" % k)


def fx_fire_band(samples):
    """Flashfire's wave, whole, from the game's camera (owner after T118's draft 3: "it looks like a ring burner on a
    stove"; the mock-up's wave is a body of fire): a band of flames of every size, tallest at the crest, its lip curling
    out, scattering to embers on a scorched middle; 10 frames of 320 x 248 in a 5 x 2 grid at 0.55 of real size, the
    ring's middle at (160, 140)."""
    frames = [wave_frame(k, st, samples * 2) for k, st in enumerate(wave_stages())]   # twice: its grain shows, drawn 1.8x
    a = fire_by_brightness(as_fire(frames, 0.999))
    return np.concatenate([a[:, :WAVE_W * 5], a[:, WAVE_W * 5:]], 0)


def fire_by_brightness(a, mix=0.75, lift=2.2):
    """Colour each pixel of a light strip by its own brightness through the FIRE ramp, as a fire's colour follows its
    heat: dim fire deep orange, bright fire white. A thin wisp of white-hot heat otherwise renders dim and pale, grey
    on the floor (T118 draft 4's small flames)."""
    xs = np.array([p for p, _ in FIRE])
    cs = np.array([c for _, c in FIRE])
    out = a.copy()
    out[..., 3] = (1 - np.exp(-lift * a[..., 3])) / (1 - np.exp(-lift))   # mid-tones lifted: a fire is bright through
    t = out[..., 3]
    ramp = np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1)
    ramp = ramp / np.maximum(ramp.max(-1, keepdims=True), 1e-4)
    out[..., :3] = np.clip(a[..., :3] * (1 - mix) + ramp * mix, 0, 1)
    return out




FX = {   # slot -> builder
    "fireball": R.fx_fireball,
    "burst": R.fx_burst,
    "torch": R.fx_torch,
    "pillar": fx_pillar,
    "fire_band": fx_fire_band,
    "burnt": R.fx_burnt,
    "ash_front": R.fx_ash_front,
    "ash_back": R.fx_ash_back,
    "runes_cinders": R.fx_runes_cinders,
    "sigils": R.fx_sigils,   # both rows (Iron Skin's, Ash Ward's); Ashcaller two reads Ash Ward's
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--sheet")
    ap.add_argument("--samples", type=int, default=32)
    a = ap.parse_args()
    os.makedirs(R.OUT, exist_ok=True)
    paths = []
    t_all = time.time()
    for slot in [k for k in FX if not a.only or k in a.only]:
        t0 = time.time()
        print("fx_%s ..." % slot, flush=True)
        paths.append(R.save(slot, FX[slot](a.samples)))
        print("  %.1f s" % (time.time() - t0), flush=True)
    print("all: %.1f s" % (time.time() - t_all))
    if a.sheet:
        R.contact_sheet(paths, a.sheet)


if __name__ == "__main__":
    main()
