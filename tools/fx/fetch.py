# Downloads the free CC0 packs the effects mock-ups draw with, into tools/.cache/fx/ (git-ignored).
# usage: python3 -I tools/fx/fetch.py      (does nothing for a pack already there)
import os, sys, zipfile, urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CACHE = os.path.join(ROOT, "tools", ".cache", "fx")
PACKS = {   # folder: OpenGameArt download (both CC0; see EFFECTS.md section 9)
    "kenney": "https://opengameart.org/sites/default/files/kenney_particlePack.zip",        # Kenney Particle Pack
    "fireandspell": "https://opengameart.org/sites/default/files/anims_0.zip",               # Fire and spell animations
}

def extract(zpath, dest):
    """Unzip, refusing any entry that would land outside dest (the archives are downloads)."""
    dest = os.path.realpath(dest)
    with zipfile.ZipFile(zpath) as z:
        for m in z.infolist():
            if m.filename.startswith("__MACOSX") or m.is_dir():
                continue
            target = os.path.realpath(os.path.join(dest, m.filename))
            if not target.startswith(dest + os.sep):
                sys.exit(f"refusing {m.filename!r}: outside {dest}")
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with z.open(m) as src, open(target, "wb") as out:
                out.write(src.read())

for name, url in PACKS.items():
    folder = os.path.join(CACHE, name); x = os.path.join(folder, "x")
    if os.path.isdir(x) and os.listdir(x):
        continue
    os.makedirs(folder, exist_ok=True)
    zpath = os.path.join(folder, "pack.zip")
    print("fetching", name)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; asset-fetch)"})
    with urllib.request.urlopen(req, timeout=120) as r, open(zpath, "wb") as f:
        f.write(r.read())
    extract(zpath, x)
print("packs ready in", CACHE)
