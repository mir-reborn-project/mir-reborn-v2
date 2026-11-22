"""Downloads CC0 textures from Poly Haven (https://polyhaven.com, licence:
https://polyhaven.com/license) into tools/.cache/ (git-ignored), for the
texture and prop generators. Only the processed results in tiles/ are
committed.

    from polyhaven import photo
    img = photo("cobblestone_floor_04")   # PIL RGB image of the diffuse map
"""
import json
import os
import urllib.request

from PIL import Image

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".cache")
# Poly Haven's API refuses default library user agents; a plain generic one is fine.
HEADERS = {"User-Agent": "game-texture-fetch/1.0"}


def _get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


KINDS = {"Diffuse": "diff", "nor_gl": "nor_gl", "AO": "ao", "Displacement": "disp"}


def photo(asset, res="1k", kind="Diffuse"):
    """One of the asset's maps ("Diffuse", "nor_gl", "AO", "Displacement") as a PIL image, downloaded once
    and cached. Diffuse comes back RGB, normals RGB, AO and Displacement as L; None if the asset has no such map."""
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, "%s_%s_%s.jpg" % (asset, KINDS[kind], res))
    if not os.path.exists(path):
        files = json.loads(_get("https://api.polyhaven.com/files/" + asset))
        try:
            data = _get(files[kind][res]["jpg"]["url"])
        except KeyError:
            return None
        with open(path, "wb") as f:
            f.write(data)
    img = Image.open(path)
    return img.convert("L") if kind in ("AO", "Displacement") else img.convert("RGB")
