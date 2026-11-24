#!/usr/bin/env python3
"""Builds the ambience and town sounds in sounds/ (T40): looping beds, spot sounds, effects.

Recordings are CC0 files from OpenGameArt (SOURCES, downloaded to tools/.cache/sounds).
OpenGameArt has no CC0 bells, owls, chant or crowd murmur, so those (and the cave drips)
are synthesised here. Every output is a mono OGG Vorbis slot, sounds/<id>_<n>.ogg, named in
data/sounds.gd; credits in sounds/CREDITS.md.

    pip install numpy scipy        (and ffmpeg on the PATH)
    python3 tools/gen_sounds.py               # everything
    python3 tools/gen_sounds.py chant owl     # only slots that start with these ids

Loops are seamless: a recording's end is crossfaded into its start; a synthesised loop is
rendered past its end and the overhang (reverb tails too) folded back onto its start, and
its filters and reverb run as if it repeated forever.
"""
import os
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

import numpy as np
from scipy import signal

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CACHE = os.path.join(ROOT, "tools", ".cache", "sounds")
OUT = os.path.join(ROOT, "sounds")
SR = 32000
OGA = "https://opengameart.org/sites/default/files/"
# cache file -> path under OGA (each page says CC0; pages listed in sounds/CREDITS.md)
SOURCES = {
    "Seagull_Ambient_1.wav": "Seagull%20Ambient%201.wav",
    "Seagull_Ambient_4.wav": "Seagull%20Ambient%204.wav",
    "Seagull_Ambient_5.wav": "Seagull%20Ambient%205.wav",
    "Seagull_Ambient_6.wav": "Seagull%20Ambient%206.wav",
    "Seagull_Big_Ambient_2.wav": "Seagull%20Big%20Ambient%202.wav",
    "amb_morning_0.ogg": "amb_morning_0.ogg",
    "windy_ambiance_0.ogg": "windy_ambiance_0.ogg",
    "crickets-oneloop.mp3": "crickets-oneloop.mp3",
    "dungeon_ambient_1_0.ogg": "dungeon_ambient_1_0.ogg",
    "fire.wav": "fire.wav",
    "blacksmithhammer.wav": "blacksmithhammer.wav",
    "forger_0.ogg": "forger_0.ogg",
    "dog_barking_mono.wav": "dog_barking_mono.wav",
    "rpg_sound_pack.zip": "rpg_sound_pack.zip",
    "100-CC0-SFX_0.zip": "100-CC0-SFX_0.zip",
    "JRPG_Piano.mp3": "JRPG%20Piano.mp3",
    "JRPG2_Piano.mp3": "JRPG2%20Piano.mp3",
}
for _i in range(1, 5):
    SOURCES["wave_0%d_cc0-18363__jasinski__alkaibeach.flac" % _i] = "wave_0%d_cc0-18363__jasinski__alkaibeach.flac" % _i


# ---------------------------------------------------------------- files

def fetch(name):
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        req = urllib.request.Request(OGA + SOURCES[name], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        with open(path, "wb") as f:
            f.write(data)
    return path


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def load(name, member=None):
    """A source as mono floats at SR; member: a file inside a zip source."""
    path = fetch(name)
    if member is None:
        return decode(path)
    with zipfile.ZipFile(path) as z, tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, "m" + os.path.splitext(member)[1])
        with open(out, "wb") as f:
            f.write(z.read(member))
        return decode(out)


def save(slot, x, q):
    x = np.asarray(x, np.float64)
    pk = np.max(np.abs(x))
    if pk > 0.97:
        x = x * (0.97 / pk)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, slot + ".ogg")
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "x.f32")
        x.astype(np.float32).tofile(raw)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", raw,
                        "-c:a", "libvorbis", "-q:a", str(q), out], check=True)
    rms = 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9)
    print("%-12s %5.1f s  rms %6.1f dB  %4d KB" % (slot, len(x) / SR, rms, os.path.getsize(out) // 1024))


# ---------------------------------------------------------------- signal helpers

def filt(x, kind, f, order=2):
    sos = signal.butter(order, np.array(f, dtype=float) / (SR / 2), kind, output="sos")
    return signal.sosfilt(sos, x)


def hp(x, f, order=2):
    return filt(x, "highpass", f, order)


def lp(x, f, order=2):
    return filt(x, "lowpass", f, order)


def bp(x, lo, hi, order=2):
    return filt(x, "bandpass", [lo, hi], order)


def circ(fn, x):
    """Runs a filter over a loop as if it repeated forever, so the result loops seamlessly."""
    return fn(np.concatenate([x, x]))[len(x):]


def reverb_ir(rt60, seed=0, pre=0.015, damp=0.45):
    rng = np.random.default_rng(seed)
    n = int(SR * rt60 * 1.15)
    t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    low = lp(noise, 1500)
    ir = low * np.exp(-6.91 * t / rt60) + 0.7 * (noise - low) * np.exp(-6.91 * t / (rt60 * damp))
    p, ramp = int(pre * SR), int(0.008 * SR)
    ir[:p] = 0.0
    ir[p:p + ramp] *= np.linspace(0.0, 1.0, ramp)
    return ir / np.sqrt(np.sum(ir ** 2))


def verb(x, rt60, mix, seed=0, loop=False):
    """Dry/wet reverb. A one-shot gets its tail appended; a loop wraps it round (loop=True)."""
    ir = reverb_ir(rt60, seed)
    if loop:
        k = int(np.ceil(len(ir) / len(x))) + 1
        return (1.0 - mix) * x + mix * signal.fftconvolve(np.tile(x, k + 1), ir)[k * len(x):(k + 1) * len(x)]
    d = np.concatenate([x, np.zeros(len(ir))])
    return (1.0 - mix) * d + mix * signal.fftconvolve(d, ir)[:len(d)]


def peak(x, db=-1.0):
    return x * (10 ** (db / 20) / max(np.max(np.abs(x)), 1e-9))


def level(x, db=-20.0):
    return x * (10 ** (db / 20) / max(np.sqrt(np.mean(x ** 2)), 1e-9))


def fades(x, fin=0.01, fout=0.05):
    y = x.copy()
    a, b = min(len(y), int(fin * SR)), min(len(y), int(fout * SR))
    if a:
        y[:a] *= np.linspace(0.0, 1.0, a)
    if b:
        y[-b:] *= np.linspace(1.0, 0.0, b)
    return y


def trim(x, floor_db=-55.0):
    """Cuts silence off both ends (keeping 5 ms of lead-in) and fades the end."""
    a = np.abs(x)
    idx = np.nonzero(a > a.max() * 10 ** (floor_db / 20))[0]
    s = max(0, idx[0] - int(0.005 * SR))
    return fades(x[s:idx[-1] + 1], 0.003, 0.08)


def repitch(x, factor):
    """Higher and shorter for factor > 1 (a tape speed change)."""
    n = int(len(x) / factor)
    return np.interp(np.arange(n) * factor, np.arange(len(x)), x)


def place(events, seconds):
    """Mixes (time, sound, gain) events into one buffer."""
    buf = np.zeros(int(seconds * SR))
    for t, x, g in events:
        i = int(t * SR)
        n = min(len(x), len(buf) - i)
        if n > 0:
            buf[i:i + n] += g * x[:n]
    return buf


def fold(buf, n):
    """A loop of n samples from a longer render: the overhang is added back onto the start."""
    y = buf[:n].copy()
    over = buf[n:]
    while len(over):
        k = min(n, len(over))
        y[:k] += over[:k]
        over = over[k:]
    return y


def loop_from(x, start, seconds, xfade):
    """A seamless loop cut from a recording: its end runs on into its start through a crossfade."""
    n, k, s = int(seconds * SR), int(xfade * SR), int(start * SR)
    seg = x[s:s + n + k]
    assert len(seg) == n + k, "recording too short for the loop"
    th = np.linspace(0.0, np.pi / 2, k)
    out = seg[:n].copy()
    out[:k] = seg[:k] * np.sin(th) + seg[n:] * np.cos(th)
    return out


def steady(x, seconds, step=0.5):
    """Start (s) of the evenest stretch of a recording: few loud events that would repeat each loop."""
    w, hop = int(SR), int(step * SR)
    d = 20 * np.log10(np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, hop)]) + 1e-9)
    n, med = int(seconds / step), np.median(d)
    if len(d) <= n:
        return 0.0
    scores = [np.std(d[i:i + n]) + max(0.0, d[i:i + n].max() - med - 6.0) for i in range(0, len(d) - n)]
    return int(np.argmin(scores)) * step


def rec_loop(name, seconds, xfade, hpf, lpf=None):
    x = hp(load(name), hpf)
    if lpf:
        x = lp(x, lpf)
    return level(loop_from(x, steady(x, seconds + xfade), seconds, xfade), -20)


# ---------------------------------------------------------------- voices (chant and murmur)

CR = 400  # control rate (Hz) of the pitch, vowel and loudness curves
VOWELS = {  # formants (Hz) and bandwidths of a man's voice; a woman's are shifted up 17%
    "a": [(730, 80), (1090, 90), (2440, 120), (3400, 200)],
    "e": [(530, 70), (1840, 100), (2480, 120), (3500, 200)],
    "i": [(280, 60), (2250, 100), (2900, 140), (3600, 200)],
    "o": [(570, 70), (840, 80), (2410, 120), (3400, 200)],
    "u": [(320, 60), (800, 80), (2240, 120), (3400, 200)],
}


def to_audio(curve, n):
    return np.interp(np.arange(n) / SR * CR, np.arange(len(curve)), curve)


def soften(curve, seconds):
    k = max(1, int(seconds * CR))
    w = np.hanning(2 * k + 1)
    w /= w.sum()
    return np.convolve(np.concatenate([np.full(k, curve[0]), curve, np.full(k, curve[-1])]), w, mode="valid")


def buzz(f0, rng, kmax, breath):
    """Band-limited glottal buzz (harmonics at 1/k up to kmax Hz) plus breath pulsed with it."""
    phi = 2 * np.pi * np.cumsum(f0) / SR
    y = np.zeros(len(f0))
    for k in range(1, int(kmax / f0.min()) + 1):
        a = np.clip((kmax - k * f0) / 400.0, 0.0, 1.0)
        if a.max() <= 0.0:
            break
        y += a / k * np.sin(k * phi)
    if breath:
        y += breath * rng.standard_normal(len(f0)) * (0.5 + 0.5 * np.cos(phi))
    return y


def tract(x, vowel, shift):
    """The vocal tract: four formant resonators in a row (unity gain at 0 Hz)."""
    for f, bw in VOWELS[vowel]:
        r = np.exp(-np.pi * bw * shift / SR)
        c = 2 * r * np.cos(2 * np.pi * f * shift / SR)
        x = signal.lfilter([1 - c + r * r], [1, -c, r * r], x)
    return x


def voice(f0, weights, env, rng, shift=1.0, kmax=4000.0, breath=0.04):
    """One singer or talker; f0 and env are audio-rate, weights maps vowel -> audio-rate weight."""
    src = buzz(f0, rng, kmax, breath)
    out = np.zeros(len(src))
    for v, w in weights.items():
        if w.max() > 1e-3:
            out += w * tract(src, v, shift)
    return out * env


def chant():
    """Monks far off in the stone: a modal line (D Dorian, my own) sung in unison and an octave
    below over a held D-A drone, drowned in a long cave reverb and dulled: more tone than words."""
    rng = np.random.default_rng(23)
    beat, rest, d3 = 0.66, 2.8, 146.83
    phrases = [  # (semitones from D3, beats, vowel)
        [(0, 2, "o"), (3, 1, "a"), (5, 1, "a"), (7, 3, "o"), (7, 1, "e"), (7, 1, "a"), (8, 1, "o"), (7, 2, "u"), (5, 1, "a"), (7, 4, "o")],
        [(7, 1, "a"), (10, 2, "o"), (8, 1, "a"), (7, 2, "e"), (5, 1, "o"), (3, 2, "a"), (5, 1, "u"), (2, 2, "o"), (0, 4, "u")],
        [(-2, 2, "o"), (0, 1, "a"), (2, 1, "e"), (3, 3, "a"), (2, 1, "o"), (0, 1, "a"), (2, 2, "o"), (-2, 1, "u"), (0, 5, "o")],
        [(7, 2, "a"), (7, 1, "o"), (5, 1, "a"), (7, 1, "e"), (8, 2, "o"), (7, 1, "a"), (5, 2, "o"), (3, 1, "a"), (2, 2, "u"), (0, 4, "o")],
    ]
    notes, spans, t = [], [], 0.8
    for ph in phrases:
        s = t
        for st, beats, v in ph:
            notes.append((t, st, v))
            t += beats * beat
        spans.append((s, t))
        t += rest
    L = int(t * SR)
    seconds = L / SR
    total = seconds + 9.0
    n, n_cr = int(total * SR), int(total * CR) + 1
    tc = np.arange(n_cr) / CR
    semi, art, env = np.zeros(n_cr), np.ones(n_cr), np.zeros(n_cr)
    vow = {v: np.zeros(n_cr) for v in VOWELS}
    for i, (s, st, v) in enumerate(notes):
        m = (tc >= s) & (tc < (notes[i + 1][0] if i + 1 < len(notes) else total))  # held through rests
        semi[m] = st
        vow[v][m] = 1.0
        art[(tc >= s) & (tc < s + 0.07)] = 0.72  # a soft dip at each new syllable
    for s, e in spans:
        env[(tc >= s) & (tc < e)] = 1.0
    env = soften(env, 0.3) * art
    mel = np.zeros(n)
    for octv in (0, 0, 0, 0, -12, -12):
        lag = int(rng.uniform(-0.05, 0.05) * CR)
        drift = soften(rng.standard_normal(n_cr), 0.8)
        drift *= 0.002 / drift.std()
        vib = 0.003 * np.sin(2 * np.pi * rng.uniform(4.6, 5.6) * tc + rng.uniform(0, 6.3))
        f0 = d3 * 2 ** ((soften(np.roll(semi, lag), 0.06) + octv + rng.normal(0, 6) / 100) / 12) * (1 + vib + drift)
        ws = {v: to_audio(soften(np.roll(w, lag), 0.12), n) for v, w in vow.items()}
        e = to_audio(soften(np.roll(env, lag), 0.03), n)
        mel += (0.6 if octv else 1.0) * voice(to_audio(f0, n), ws, e, rng, 1.0, 3200.0, 0.03)
    mel = fold(mel, L)
    # the drone (ison): exactly periodic in the loop, rendered twice so its filters have settled
    t2 = np.arange(2 * L) / SR
    drone = np.zeros(2 * L)
    for f_base, g, ph in ((d3 / 2, 1.0, 0.0), (d3 / 2, 0.9, 2.0), (d3 / 2, 0.8, 4.0), (d3 * 0.75, 0.5, 1.0), (d3 * 0.75, 0.45, 3.0)):
        f = round(f_base * seconds * 2 ** (rng.normal(0, 5) / 1200)) / seconds
        m1, m2 = int(rng.integers(1, 4)), int(rng.integers(4, 9))
        f0 = f * (1 + 0.0025 * np.sin(2 * np.pi * m1 * t2 / seconds + rng.uniform(0, 6.3))
                  + 0.0015 * np.sin(2 * np.pi * m2 * t2 / seconds + rng.uniform(0, 6.3)))
        wo = 0.5 + 0.5 * np.sin(2 * np.pi * 3 * t2 / seconds + ph)
        amp = 0.8 + 0.2 * np.sin(2 * np.pi * 2 * t2 / seconds + rng.uniform(0, 6.3))
        drone += g * voice(f0, {"o": wo, "u": 1 - wo}, amp, rng, 1.0, 2500.0, 0.0)
    drone = drone[L:]
    mix = level(mel, -20) + 0.55 * level(drone, -20)
    y = verb(mix, 5.5, 0.72, seed=4, loop=True)
    return level(circ(lambda v: lp(hp(v, 45), 2300), y), -20)


def babble_phrase(rng, base, shift):
    """A few syllables of made-up speech: falling pitch, the odd accent, a hiss now and then."""
    k = int(rng.integers(3, 13))
    durs = rng.uniform(0.1, 0.24, k)
    starts = np.concatenate([[0.0], np.cumsum(durs)[:-1]])
    seconds = durs.sum() + 0.12
    n_cr, n = int(seconds * CR) + 1, int(seconds * SR)
    tc = np.arange(n_cr) / CR
    f0 = base * (1.12 - 0.26 * tc / seconds)
    vow = {v: np.zeros(n_cr) for v in VOWELS}
    env = np.zeros(n_cr)
    for s, d in zip(starts, durs):
        m = (tc >= s) & (tc < s + d)
        x = (tc[m] - s) / d
        env[m] = np.sin(np.pi * x) ** 0.7 * rng.uniform(0.55, 1.0)
        vow[rng.choice(list(VOWELS), p=[0.26, 0.24, 0.16, 0.2, 0.14])][m] = 1.0
        if rng.random() < 0.25:
            f0[m] *= 1 + 0.14 * np.sin(np.pi * x)
    ws = {v: to_audio(soften(w, 0.03), n) for v, w in vow.items()}
    y = voice(to_audio(soften(f0, 0.04), n), ws, to_audio(soften(env, 0.015), n), rng, shift, 3600.0, 0.06)
    y = 0.1 * y / max(np.sqrt(np.mean(y ** 2)), 1e-9)
    for s in starts:
        if rng.random() < 0.3:
            m, i = int(rng.uniform(0.04, 0.09) * SR), int(s * SR)
            y[i:i + m] += (0.25 * bp(rng.standard_normal(m), 2500, 6500) * np.hanning(m))[:len(y) - i]
    return y


def murmur():
    """Distant talk round the plaza: seven pairs taking turns, near and far, none of it words."""
    rng = np.random.default_rng(31)
    seconds = 40.0
    L = int(seconds * SR)
    buf = np.zeros(L + 8 * SR)
    for _ in range(7):
        gain, cut = 10 ** (rng.uniform(-11, 0) / 20), rng.uniform(1300, 2800)
        talkers = [(rng.uniform(98, 135), 1.0) if rng.random() < 0.55 else (rng.uniform(175, 225), 1.17) for _ in range(2)]
        part = np.zeros(len(buf))
        t, who = rng.uniform(0, 3), 0
        end = t + seconds  # one lap of this pair's talk: nothing may run into its own start
        while t < end:
            base, shift = talkers[who]
            for _ in range(int(rng.integers(1, 4))):
                ph = babble_phrase(rng, base * rng.uniform(0.95, 1.05), shift)
                if t + len(ph) / SR > end:
                    t = end
                    break
                i = int(t * SR)
                part[i:i + len(ph)] += ph
                t += len(ph) / SR + rng.uniform(0.12, 0.45)
            who = 1 - who
            t += rng.uniform(0.15, 0.9) + (rng.uniform(2.0, 5.0) if rng.random() < 0.15 else 0.0)
        buf += gain * lp(part, cut)
    y = verb(fold(buf, L), 0.9, 0.35, seed=6, loop=True)
    return level(circ(lambda v: lp(hp(v, 120), 2200), y), -20)


def crowd():
    """The Tarred Gull's drinkers (owner, after the tavern went in: the murmur up close sounded off,
    "a distortion feel"): the town's murmur laid three times over itself a third of a loop apart, so
    no one made-up voice stands out, dulled to 1.4 kHz and given more of the room: a warm hubbub."""
    x = murmur()
    n = len(x)
    y = x + 0.85 * np.roll(x, n // 3) + 0.7 * np.roll(x, 2 * n // 3)
    y = circ(lambda v: lp(hp(v, 160), 1400, 4), y)
    return level(verb(y, 1.1, 0.45, seed=12, loop=True), -20)


# ---------------------------------------------------------------- bells, owls, drips

BELL = [  # partial: ratio to the prime, amplitude, ring time (s); hum, prime, tierce, quint, nominal...
    (0.5, 0.5, 10.0), (1.0, 0.42, 7.0), (1.19, 0.5, 5.5), (1.5, 0.2, 3.8), (2.0, 0.7, 4.2),
    (2.51, 0.24, 2.6), (2.66, 0.18, 2.2), (3.01, 0.16, 1.7), (4.17, 0.1, 1.1), (5.43, 0.06, 0.7), (6.8, 0.04, 0.45),
]


def bell_strike(rng, prime, seconds, ring):
    t = np.arange(int(seconds * SR)) / SR
    y = np.zeros(len(t))
    for r, a, t60 in BELL:
        f = prime * r
        if f > 0.45 * SR:
            continue
        beat = rng.uniform(0.25, 1.1)  # every partial is a slightly split pair: the bell's warble
        for df in (-beat / 2, beat / 2):
            y += 0.5 * a * np.sin(2 * np.pi * (f + df) * t + rng.uniform(0, 2 * np.pi)) * np.exp(-6.91 * t / (t60 * ring))
    k = int(0.03 * SR)
    y[:k] += 0.25 * bp(rng.standard_normal(k), 1800, 6000) * np.exp(-np.arange(k) / (0.006 * SR))
    a = int(0.002 * SR)
    y[:a] *= np.linspace(0.0, 1.0, a)
    return y


def toll(times, prime, seed, ring=1.0, cut=2600, rt=2.2, mix=0.35):
    """A bell heard across town: strikes at `times` (s), dulled by distance, in the streets' echo."""
    rng = np.random.default_rng(seed)
    tail = 9.0 * ring
    ev = [(t, bell_strike(rng, prime, tail, ring), rng.uniform(0.85, 1.0)) for t in times]
    y = verb(lp(place(ev, times[-1] + tail), cut), rt, mix, seed)
    return peak(trim(y, -50), -1.0)


def hoot(rng, f0, dur, glide=-0.05, pulses=0.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    f = f0 * (1 + 0.025 * np.sin(np.pi * np.minimum(u * 1.6, 1.0))) * (1 + glide * u ** 2)
    phi = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(phi) + 0.13 * np.sin(2 * phi + 0.4) + 0.035 * np.sin(3 * phi + 1.1)
    env = np.minimum(1.0, t / 0.07) ** 1.5 * np.clip((dur - t) / 0.16, 0.0, 1.0) ** 1.2
    if pulses:  # a tawny owl's last note: quick beats running into one long hoo
        env *= 1 - 0.8 * (0.5 + 0.5 * np.cos(2 * np.pi * pulses * t)) * np.clip(1 - t / (0.45 * dur), 0.0, 1.0)
    breath = 0.06 * bp(rng.standard_normal(n), f0 * 0.7, f0 * 2.5)
    breath[:int(0.06 * SR)] *= 3.0  # the h of hoo
    return (y + breath) * env


def owl(kind, seed):
    rng = np.random.default_rng(seed)
    if kind == 1:  # hooo ... hu, hu-hu-huhoooo
        ev = [(0.0, hoot(rng, 470, 0.8, -0.06), 1.0), (3.2, hoot(rng, 450, 0.14, 0.0), 0.6),
              (3.62, hoot(rng, 462, 1.35, -0.07, 11.0), 0.95)]
    elif kind == 2:  # one long hoot, answered lower
        ev = [(0.0, hoot(rng, 455, 0.9, -0.08), 1.0), (2.3, hoot(rng, 430, 0.75, -0.08), 0.7)]
    else:  # a deeper owl: hoo, hoo-hoo, hoo
        ev = [(0.0, hoot(rng, 330, 0.42, -0.04), 1.0), (0.75, hoot(rng, 335, 0.2, 0.0), 0.8),
              (1.02, hoot(rng, 335, 0.22, 0.0), 0.85), (1.55, hoot(rng, 320, 0.5, -0.06), 0.9)]
    y = place(ev, ev[-1][0] + len(ev[-1][1]) / SR + 0.1)
    return peak(trim(verb(lp(y, 2400), 1.7, 0.45, seed), -50), -1.0)


def drop(f1, f2):
    """A water drop: a tiny bubble ringing up in pitch."""
    t = np.arange(int(0.25 * SR)) / SR
    f = f1 * (f2 / f1) ** np.clip(t / 0.035, 0.0, 1.0)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.022) * (1 - np.exp(-t / 0.0006))


def drip(seed, drops):
    y = place([(t, drop(f1, f2), g) for t, f1, f2, g in drops], drops[-1][0] + 0.3)
    return peak(trim(verb(y, 3.4, 0.62, seed), -50), -1.0)


# ---------------------------------------------------------------- recordings

def harbour():
    """Water against the quay: a slow sea wash with the odd wave slapping in."""
    rng = np.random.default_rng(41)
    seconds = 48.0
    L = int(seconds * SR)
    t = np.arange(L) / SR
    swell = (0.5 + 0.5 * np.sin(2 * np.pi * 6 * t / seconds + 0.7)) ** 1.5
    swell2 = 0.5 + 0.5 * np.sin(2 * np.pi * 11 * t / seconds + 2.1)
    rumble = level(circ(lambda v: lp(v, 500), rng.standard_normal(L)), -20)
    foam = level(circ(lambda v: bp(v, 900, 4000), rng.standard_normal(L)), -20)
    sea = rumble * (0.45 + 0.55 * swell) + 0.3 * foam * swell * swell2
    waves = [fades(lp(hp(load("wave_0%d_cc0-18363__jasinski__alkaibeach.flac" % i), 90), 3500), 0.02, 0.3) for i in range(1, 5)]
    ev, tt = [], rng.uniform(0, 2)
    while tt < seconds:
        w = repitch(waves[int(rng.integers(4))], rng.uniform(0.9, 1.04))
        ev.append((tt, level(w, -20), 10 ** (rng.uniform(-9, -2) / 20)))
        tt += rng.uniform(3.2, 6.5)
    y = level(sea, -24) + level(fold(place(ev, seconds + 8), L), -22)
    return level(circ(lambda v: lp(v, 4500), y), -20)


def gull(name, seed):
    return peak(trim(verb(lp(hp(load(name), 380, 4), 9000), 1.0, 0.18, seed), -50), -1.0)


def anvil(seed, pattern):
    """Hammer blows from the smithy, with light taps between, heard from the street."""
    rng = np.random.default_rng(seed)
    hit = hp(load("blacksmithhammer.wav"), 120)
    ev = []
    for t, g in pattern:
        h = repitch(hit, rng.uniform(0.97, 1.03))
        ev.append((t, lp(h, 3500) if g < 0.5 else h, g))
    y = place(ev, pattern[-1][0] + 0.6)
    return peak(trim(verb(lp(y, 7000), 0.8, 0.22, seed)), -1.0)


def dog(factor, seed):
    x = repitch(hp(load("dog_barking_mono.wav"), 150), factor)
    return peak(trim(verb(lp(x, 2400), 1.2, 0.4, seed)), -1.0)


def clink(member, seed):
    return peak(trim(verb(lp(load("100-CC0-SFX_0.zip", member), 6000), 0.6, 0.25, seed)), -1.0)


def effect(zip_name, member, longest=1.5):
    x = trim(load(zip_name, member), -50)
    return peak(fades(x[:int(longest * SR)], 0.002, 0.08), -1.0)



# ---------------------------------------------------------------- the new lands (T68)

def gusts(rng, L, seconds, n_swell, depth):
    """Slow loudness swells for a wind bed (smooth, and periodic so the loop is seamless)."""
    t = np.arange(L) / SR
    m = np.zeros(L)
    for k in range(1, n_swell + 1):
        m += rng.uniform(0.4, 1.0) / k * np.sin(2 * np.pi * k * t / seconds + rng.uniform(0, 6.28))
    m = m / np.max(np.abs(m))
    return 1.0 - depth + depth * (0.5 + 0.5 * m) ** 1.5


def heath():
    """Wind over open ground: a broad moving rush with the hiss of dry grass in the gusts."""
    rng = np.random.default_rng(68)
    seconds = 40.0
    L = int(seconds * SR)
    g = gusts(rng, L, seconds, 5, 0.75)
    rush = level(circ(lambda v: bp(v, 120, 900, 2), rng.standard_normal(L)), -20)
    grass = level(circ(lambda v: bp(v, 2200, 5200, 2), rng.standard_normal(L)), -20)
    return level(rush * g + 0.35 * grass * g ** 3, -20)


def barrows():
    """A cold low wind: a deep slow moan with a thin whistle drifting over it."""
    rng = np.random.default_rng(69)
    seconds = 48.0
    L = int(seconds * SR)
    t = np.arange(L) / SR
    g = gusts(rng, L, seconds, 4, 0.8)
    low = level(circ(lambda v: lp(v, 260, 3), rng.standard_normal(L)), -20)
    mid = level(circ(lambda v: bp(v, 300, 700, 2), rng.standard_normal(L)), -20)
    f = 780 + 90 * np.sin(2 * np.pi * 3 * t / seconds) + 40 * np.sin(2 * np.pi * 7 * t / seconds + 1.0)
    whistle = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 2 * t / seconds - 1.2)) ** 6
    return level(low * g + 0.35 * mid * g ** 2 + 0.05 * whistle * g, -20)


def croak(f0, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    pulse = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * (f0 * 0.05 + 28) * t))   # the throat's rattle
    phi = 2 * np.pi * np.cumsum(f0 * (1 + 0.15 * np.exp(-t / 0.05))) / SR
    y = (np.sin(phi) + 0.5 * np.sin(2 * phi) + 0.25 * np.sin(3 * phi)) * (0.35 + 0.65 * pulse)
    return bp(y, 250, 2200) * np.minimum(1.0, t / 0.01) * np.clip((dur - t) / 0.06, 0.0, 1.0)


def marsh():
    """Slow water in reeds, a thin hiss of stems, and a frog chorus far and near."""
    rng = np.random.default_rng(70)
    seconds = 36.0
    L = int(seconds * SR)
    g = gusts(rng, L, seconds, 4, 0.5)
    water = level(circ(lambda v: bp(v, 150, 1100, 2), rng.standard_normal(L)), -20)
    reeds = level(circ(lambda v: bp(v, 3000, 6500, 2), rng.standard_normal(L)), -20)
    ev, t = [], rng.uniform(0, 1)
    while t < seconds:
        f0 = rng.choice([310, 380, 460])
        for k in range(int(rng.integers(1, 4))):
            ev.append((t + 0.16 * k, croak(f0 * rng.uniform(0.95, 1.05), rng.uniform(0.08, 0.14)),
                       10 ** (rng.uniform(-14, -5) / 20)))
        t += rng.uniform(0.25, 1.4)
    frogs = fold(place(ev, seconds + 2), L)
    y = 0.8 * water * (0.6 + 0.4 * g) + 0.2 * reeds * g + 0.55 * level(circ(lambda v: lp(v, 4000), frogs), -20)
    return level(y, -20)


def chirp(f1, f2, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f1 + (f2 - f1) * t / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / dur) ** 0.7


def lark(seed):
    """A skylark: a long run of quick chirps and trills, rising and wandering."""
    rng = np.random.default_rng(seed)
    ev, t, base = [], 0.0, 3000.0
    while t < 3.6:
        d = rng.uniform(0.03, 0.09)
        f = base * rng.uniform(0.85, 1.25)
        ev.append((t, chirp(f, f * rng.uniform(0.8, 1.35), d), rng.uniform(0.5, 1.0)))
        t += d + rng.uniform(0.005, 0.05)
        base = min(base + rng.uniform(-60, 90), 4200)
    return peak(trim(verb(hp(place(ev, t + 0.1), 1500), 1.2, 0.3, seed), -50), -1.0)


def curlew(seed):
    """A curlew: a rising slurred whistle, then the bubbling trill running down."""
    rng = np.random.default_rng(seed)
    first = chirp(950, 1350, 0.55) * np.minimum(1.0, np.arange(int(0.55 * SR)) / (0.1 * SR))
    ev, t = [(0.0, first, 1.0)], 0.7
    for k in range(18):
        f = 1550 - 18 * k + rng.uniform(-25, 25)
        ev.append((t, chirp(f * 0.93, f * 1.07, 0.07), 0.55 + 0.35 * np.sin(np.pi * k / 18)))
        t += 0.085 - 0.001 * k
    return peak(trim(verb(lp(place(ev, t + 0.2), 4500), 1.6, 0.35, seed), -50), -1.0)


def caw(rng, f0, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (1 + 0.18 * np.exp(-t / 0.05) - 0.12 * t / dur)
    saw = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) + 0.35 * rng.standard_normal(n)
    y = bp(saw, 500, 2400) + 0.5 * bp(saw, 200, 500)
    return y * np.minimum(1.0, t / 0.02) * np.clip((dur - t) / 0.1, 0.0, 1.0) ** 0.8


def crow(seed, caws):
    rng = np.random.default_rng(seed)
    ev, t = [], 0.0
    for f0, d, gap in caws:
        ev.append((t, caw(rng, f0, d), rng.uniform(0.8, 1.0)))
        t += d + gap
    return peak(trim(verb(lp(place(ev, t + 0.1), 3500), 1.4, 0.3, seed), -50), -1.0)


RPG = "rpg_sound_pack.zip"
SFX = "100-CC0-SFX_0.zip"
# slot -> (builder, Vorbis quality). Beds first.
# ---------------------------------------------------------------- the inn's pianist

def tune(name, times, fout):
    """A recorded loop played `times` over (5 ms crossfades at the seams), its last bars faded out
    the way a player lets a piece go."""
    x = hp(load(name), 70)
    k = int(0.005 * SR)
    th = np.linspace(0.0, np.pi / 2, k)
    y = x.copy()
    for _ in range(times - 1):
        seam = y[-k:] * np.cos(th) + x[:k] * np.sin(th)
        y = np.concatenate([y[:-k], seam, x[k:]])
    return fades(y, 0.0, fout)


def piano():
    """The Tarred Gull's pianist: Joth's two CC0 solo-piano loops, each played twice with a rest
    after it, as one loop with the room's reverb wrapped round (a piece never starts on a cut)."""
    rest = lambda s: np.zeros(int(s * SR))
    x = np.concatenate([tune("JRPG_Piano.mp3", 2, 4.0), rest(5.0), tune("JRPG2_Piano.mp3", 2, 5.0), rest(6.0)])
    return level(lp(verb(x, 0.7, 0.18, 7, loop=True), 9000), -20)


SLOTS = {
    "heath_1": (heath, 0),
    "marsh_1": (marsh, 0),
    "barrows_1": (barrows, 0),
    "lark_1": (lambda: lark(1), 2),
    "lark_2": (lambda: lark(2), 2),
    "curlew_1": (lambda: curlew(1), 2),
    "curlew_2": (lambda: curlew(2), 2),
    "crow_1": (lambda: crow(1, [(430, 0.32, 0.18), (410, 0.34, 0.2), (400, 0.4, 0)]), 2),
    "crow_2": (lambda: crow(2, [(470, 0.28, 0.0)]), 2),
    "crow_3": (lambda: crow(3, [(380, 0.36, 0.25), (360, 0.45, 0)]), 2),
    "piano_1": (piano, 2),
    "harbour_1": (harbour, 0),
    "murmur_1": (murmur, 1),
    "crowd_1": (crowd, 1),
    "woods_1": (lambda: rec_loop("amb_morning_0.ogg", 58.0, 4.0, 180), 0),
    "wind_1": (lambda: rec_loop("windy_ambiance_0.ogg", 60.0, 4.0, 60), 0),
    "crickets_1": (lambda: rec_loop("crickets-oneloop.mp3", 20.0, 2.5, 900), 0),
    "cave_1": (lambda: rec_loop("dungeon_ambient_1_0.ogg", 60.0, 4.0, 30), 0),
    "chant_1": (chant, 1),
    "hearth_1": (lambda: rec_loop("fire.wav", 26.0, 3.0, 90), 0),
    "gull_1": (lambda: gull("Seagull_Ambient_1.wav", 1), 2),
    "gull_2": (lambda: gull("Seagull_Ambient_4.wav", 2), 2),
    "gull_3": (lambda: gull("Seagull_Ambient_5.wav", 3), 2),
    "gull_4": (lambda: gull("Seagull_Ambient_6.wav", 4), 2),
    "gull_5": (lambda: gull("Seagull_Big_Ambient_2.wav", 5), 2),
    "bell_1": (lambda: toll([0.0, 3.3, 6.6], 196.0, 1), 1),
    "bell_2": (lambda: toll([0.0, 3.0, 6.05, 9.1], 196.0, 2), 1),
    "shipbell_1": (lambda: toll([0.0, 0.42, 1.5, 1.92], 760.0, 3, ring=0.35, cut=5000, rt=1.2, mix=0.3), 2),
    "owl_1": (lambda: owl(1, 1), 2),
    "owl_2": (lambda: owl(2, 2), 2),
    "owl_3": (lambda: owl(3, 3), 2),
    "dog_1": (lambda: dog(1.0, 1), 2),
    "dog_2": (lambda: dog(0.88, 2), 2),
    "anvil_1": (lambda: anvil(1, [(0, 1.0), (0.62, 0.95), (1.22, 1.0), (1.84, 0.9), (2.22, 0.3), (2.47, 0.25)]), 2),
    "anvil_2": (lambda: anvil(2, [(0, 0.9), (0.56, 1.0), (1.1, 0.95), (1.64, 1.0), (2.18, 0.92), (2.72, 0.9)]), 2),
    "anvil_3": (lambda: peak(trim(verb(lp(hp(load("forger_0.ogg"), 120), 7000), 0.8, 0.22, 3)), -1.0), 2),
    "drip_1": (lambda: drip(1, [(0.0, 900, 2300, 1.0)]), 2),
    "drip_2": (lambda: drip(2, [(0.0, 1100, 2800, 1.0), (0.46, 760, 1900, 0.7)]), 2),
    "drip_3": (lambda: drip(3, [(0.0, 650, 1500, 1.0)]), 2),
    "clink_1": (lambda: clink("glass_01.ogg", 1), 2),
    "clink_2": (lambda: clink("glass_02.ogg", 2), 2),
    "clink_3": (lambda: clink("dishes_01.ogg", 3), 2),
    "coins_1": (lambda: effect(RPG, "RPG Sound Pack/inventory/coin.wav"), 2),
    "coins_2": (lambda: effect(RPG, "RPG Sound Pack/inventory/coin2.wav"), 2),
    "coins_3": (lambda: effect(RPG, "RPG Sound Pack/inventory/coin3.wav"), 2),
    "pickup_1": (lambda: effect(RPG, "RPG Sound Pack/inventory/cloth.wav"), 2),
    "pickup_2": (lambda: effect(RPG, "RPG Sound Pack/inventory/cloth-heavy.wav"), 2),
    "door_1": (lambda: effect(RPG, "RPG Sound Pack/world/door.wav"), 2),
    "door_2": (lambda: effect(SFX, "door_01.ogg"), 2),
}


def main():
    want = sys.argv[1:]
    for slot, (build, q) in SLOTS.items():
        if want and not any(slot.startswith(w) for w in want):
            continue
        save(slot, build(), q)


if __name__ == "__main__":
    main()
