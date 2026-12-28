#!/usr/bin/env python3
"""The owner's voice notes from the game, as words and places (owner, 2026-12-28; the game's side is voice_note.gd).

  python3 tools/voice_notes.py <mir-notes-....zip> [--out <folder>]

Unpacks the zip (default: tools/.cache/voice/<the zip's name>/), writes down what is said in each note and prints, note by note,
the words, where the hero stood, what stood near, where he walked meanwhile, and the pictures to look at; the same goes to
notes.md there. The words come from Whisper (small.en) running here, nothing is sent anywhere: the first run fetches it from PyPI
and GitHub into tools/.cache/voice/ (about 0.6 GB). It mishears names: read "Saltmere" for "salt mirror", and trust the picture.
"""
import argparse, json, os, re, subprocess, sys, venv, zipfile
from pathlib import Path

CACHE = Path(__file__).resolve().parent / ".cache" / "voice"
MODEL = "sherpa-onnx-whisper-small.en"
URL = f"https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/{MODEL}.tar.bz2"
MEMBER = re.compile(r"note_\d+(_end)?\.(jpg|webm|m4a|ogg)")
MOST = 200 * 1024 * 1024      # bytes unpacked: more is no zip of ours
RATE, LONGEST = 16000, 28     # Whisper hears at most 30 s at a time


def tools():
    """Runs this script again in a Python that has the two libraries, made on the first run; fetches the model."""
    try:
        import av, numpy, sherpa_onnx  # noqa: F401
    except ImportError:
        home = CACHE / "venv"
        python = home / "bin" / "python"
        if Path(sys.prefix).resolve() == home.resolve():
            raise
        if not python.exists():
            print("fetching the speech reader (first run only)...", file=sys.stderr)
            venv.create(home, with_pip=True)
        subprocess.run([python, "-m", "pip", "install", "-q", "sherpa-onnx", "av", "numpy"], check=True)
        os.execv(python, [str(python), "-I", str(Path(__file__).resolve()), *sys.argv[1:]])
    if not (CACHE / MODEL / "small.en-tokens.txt").exists():
        print("fetching its model (first run only)...", file=sys.stderr)
        CACHE.mkdir(parents=True, exist_ok=True)
        ball = CACHE / "model.tar.bz2"
        subprocess.run(["curl", "-fsSL", "-o", ball, URL], check=True)
        names = [f"{MODEL}/small.en-{p}" for p in ("encoder.int8.onnx", "decoder.int8.onnx", "tokens.txt")]
        subprocess.run(["tar", "xjf", ball, "-C", CACHE, *names], check=True)
        ball.unlink()


def unpack(path, out):
    with zipfile.ZipFile(path) as z:
        infos = [i for i in z.infolist() if i.filename == "notes.json" or MEMBER.fullmatch(i.filename)]
        if sum(i.file_size for i in infos) > MOST:
            sys.exit(f"{path}: too large to be the game's notes")
        if not any(i.filename == "notes.json" for i in infos):
            sys.exit(f"{path}: no notes.json in it: not a zip from Dev -> Notes")
        out.mkdir(parents=True, exist_ok=True)
        for i in infos:
            (out / i.filename).write_bytes(z.read(i))
    return json.loads((out / "notes.json").read_text())["notes"]


def sound(path):
    import av, numpy as np
    with av.open(str(path)) as f:
        to = av.AudioResampler(format="flt", layout="mono", rate=RATE)
        bits = [r.to_ndarray().reshape(-1) for frame in f.decode(audio=0) for r in to.resample(frame)]
        bits += [r.to_ndarray().reshape(-1) for r in to.resample(None)]
    return np.concatenate(bits) if bits else np.zeros(0, "float32")


def pieces(x):
    """Cut at the quietest moment of each piece's last eight seconds, so no word is halved."""
    import numpy as np
    step = RATE // 10
    while len(x) > LONGEST * RATE:
        tail = x[(LONGEST - 8) * RATE:LONGEST * RATE]
        loud = np.abs(tail[:len(tail) // step * step]).reshape(-1, step).mean(1)
        cut = (LONGEST - 8) * RATE + int(loud.argmin()) * step + step // 2
        yield x[:cut]
        x = x[cut:]
    yield x


def words(reader, x):
    said = []
    for piece in pieces(x):
        s = reader.create_stream()
        s.accept_waveform(RATE, piece)
        reader.decode_stream(s)
        said.append(s.result.text.strip())
    return re.sub(r"\s*\[[A-Z_ ]+\]", "", " ".join(w for w in said if w)).strip()      # (its own [BLANK_AUDIO])


def entry(n, out, reader):
    import numpy as np
    x, y = (int(v) for v in n["tile"])
    lines = [f"## Note {int(n['n'])}: {n['name']} ({n['map']}), tile {x}:{y}", ""]
    voice = out / n["voice"] if n.get("voice") and MEMBER.fullmatch(n["voice"]) else None
    if voice and voice.exists():
        heard = sound(voice)
        said = words(reader, heard)
        if not said:
            loud = float(np.abs(heard).max()) if len(heard) else 0.0
            said = f"(no words heard in {len(heard) / RATE:.0f} s; loudest {loud:.3f} of 1)"
        lines.append(f"> {said}")
    else:
        lines.append(f"> (no voice: {n.get('why') or 'the game stopped while it was being recorded'})")
    clock = float(n.get("clock", -1))
    time = "" if clock < 0 else f", {int(clock * 24):02d}:{int(clock * 1440) % 60:02d} by the game's clock"
    lines += ["", f"- {n['when']} UTC, {n['v']}, {n['hero']}, facing {n['faces']}{time}; {n['pic']}, {n['fps']}"]
    for key, label in (("shot", "Picture at the tap"), ("shot_end", "Picture at the end")):
        if n.get(key) and MEMBER.fullmatch(n[key]) and (out / n[key]).exists():
            lines.append(f"- {label} (he stands at its middle): `{out / n[key]}`")
    if len(n.get("trail", [])) > 1:
        lines.append("- He walked: " + ", ".join(f"{int(s)} s {m} {int(a)}:{b:.0f}" for s, m, a, b in n["trail"]))
    for key, label in (("who", "Near him"), ("things", "Things there")):
        if n.get(key):
            lines.append(f"- {label}: " + "; ".join(n[key]))
    lines.append(f"- To stand there: `g.load_map(\"{n['map']}\", Vector2i({x}, {y}))`")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("zip", type=Path)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if not a.zip.is_file():
        sys.exit(f"{a.zip}: no such file")
    tools()
    import sherpa_onnx
    out = (a.out or CACHE / a.zip.stem).resolve()
    notes = unpack(a.zip, out)
    part = lambda p: str(CACHE / MODEL / f"small.en-{p}")
    reader = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=part("encoder.int8.onnx"), decoder=part("decoder.int8.onnx"),
                                                        tokens=part("tokens.txt"), language="en", num_threads=min(4, os.cpu_count() or 1))
    text = f"# {len(notes)} voice note(s) from {a.zip.name}\n\n" + "\n".join(entry(n, out, reader) for n in notes)
    (out / "notes.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
