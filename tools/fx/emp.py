# The power move's colour: each class's element one step further (EFFECTS.md section 6).
# Fire hotter (blue at its edges and halo, as a gas flame, the body orange, the heart white-gold),
# the blade bloodier (crimson), the sea deeper (blue-indigo).
# A white core stays in all three; the effect's light changes with it; the world does not.
import numpy as np

ON = True   # False renders the power moves in their normal colours (for before/after)

RAMPS = {   # brightness of the additive effect -> colour (normalised to keep the brightness)
    "cinders": [(0.0, (0.28, 0.5, 1.0)), (0.32, (0.42, 0.55, 1.0)), (0.58, (1.0, 0.46, 0.16)), (0.95, (1.0, 0.64, 0.3)), (1.35, (1.0, 0.86, 0.62))],
    "fury": [(0.0, (0.55, 0.03, 0.03)), (0.4, (0.95, 0.15, 0.1)), (0.8, (1.0, 0.5, 0.42)), (1.2, (1.0, 0.9, 0.86))],
    "tithe": [(0.0, (0.2, 0.22, 0.72)), (0.4, (0.4, 0.48, 1.0)), (0.8, (0.76, 0.82, 1.0)), (1.2, (0.96, 0.97, 1.0))],
}
LIGHT = {"cinders": (1.0, 0.82, 0.8), "fury": (1.0, 0.3, 0.24), "tithe": (0.5, 0.58, 1.0)}

AMOUNT = {"cinders": 0.7, "fury": 0.85, "tithe": 0.85}

def recolor(buf, key, amount=None):
    if not ON: return buf
    amount = AMOUNT[key] if amount is None else amount
    I = buf.max(-1)
    xs = [s[0] for s in RAMPS[key]]; cols = np.array([s[1] for s in RAMPS[key]])
    c = np.stack([np.interp(I, xs, cols[:, k]) for k in range(3)], -1)
    c = c / np.maximum(c.max(-1, keepdims=True), 1e-4) * I[..., None]
    return buf * (1 - amount) + c * amount

def lights(ls, key, amount=0.8):
    if not ON: return ls
    t = np.array(LIGHT[key])
    return [(x, y, r, i, tuple(np.array(col) * (1 - amount) + t * amount)) for (x, y, r, i, col) in ls]
